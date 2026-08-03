from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .base import BaseParser
from ..core.models import GraphEdge, GraphNode, GraphParseResult, NodeType
from ..core.utils import normalize_identifier


class GitHubActionsParser(BaseParser):
    def supports(self, repo_path: Path) -> bool:
        workflows_dir = repo_path / ".github" / "workflows"
        return workflows_dir.exists() and workflows_dir.is_dir()

    def parse(self, repo_path: Path) -> GraphParseResult:
        workflows_dir = repo_path / ".github" / "workflows"
        parse_result = GraphParseResult()

        for workflow_file in sorted(workflows_dir.glob("*.yml")) + sorted(workflows_dir.glob("*.yaml")):
            with workflow_file.open("r", encoding="utf-8") as handle:
                document = yaml.safe_load(handle)
            if not isinstance(document, dict):
                continue

            workflow_name = str(document.get("name") or workflow_file.stem)
            workflow_id = f"workflow:{normalize_identifier(workflow_name)}"
            workflow_node = GraphNode(
                id=workflow_id,
                type=NodeType.WORKFLOW,
                name=workflow_name,
                description=document.get("description"),
                metadata={"source": str(workflow_file)} if workflow_file.exists() else {},
            )
            parse_result.nodes.append(workflow_node)

            jobs = document.get("jobs", {}) or {}
            for job_name, job_data in jobs.items():
                job_id = f"job:{normalize_identifier(workflow_name)}:{normalize_identifier(job_name)}"
                job_node = GraphNode(
                    id=job_id,
                    type=NodeType.JOB,
                    name=job_name,
                    description=job_data.get("name"),
                    metadata={"workflow": workflow_name, "source": str(workflow_file)},
                )
                parse_result.nodes.append(job_node)
                parse_result.edges.append(GraphEdge(source_id=workflow_id, target_id=job_id, relation="contains"))

                steps = job_data.get("steps", []) or []
                for index, step_data in enumerate(steps, start=1):
                    step_name = str(step_data.get("name") or step_data.get("id") or f"step-{index}")
                    step_id = f"step:{normalize_identifier(workflow_name)}:{normalize_identifier(job_name)}:{normalize_identifier(step_name)}"
                    step_node = GraphNode(
                        id=step_id,
                        type=NodeType.STEP,
                        name=step_name,
                        description=step_data.get("name"),
                        metadata={
                            "run": step_data.get("run"),
                            "uses": step_data.get("uses"),
                            "with": step_data.get("with"),
                            "source": str(workflow_file),
                        },
                    )
                    parse_result.nodes.append(step_node)
                    parse_result.edges.append(GraphEdge(source_id=job_id, target_id=step_id, relation="contains"))

                    self._collect_step_images(step_data, parse_result, step_id)

        return parse_result

    def _collect_step_images(self, step_data: dict[str, Any], parse_result: GraphParseResult, step_id: str) -> None:
        uses = step_data.get("uses")
        if isinstance(uses, str):
            image_id = f"image:{normalize_identifier(uses)}"
            image_node = GraphNode(
                id=image_id,
                type=NodeType.IMAGE,
                name=uses,
                description="GitHub Actions uses reference",
                metadata={"source_type": "github_action"},
            )
            parse_result.nodes.append(image_node)
            parse_result.edges.append(GraphEdge(source_id=step_id, target_id=image_id, relation="uses"))

        container = step_data.get("container")
        if isinstance(container, dict):
            image_value = container.get("image")
            if image_value:
                image_id = f"image:{normalize_identifier(image_value)}"
                image_node = GraphNode(
                    id=image_id,
                    type=NodeType.IMAGE,
                    name=image_value,
                    metadata={"source_type": "container"},
                )
                parse_result.nodes.append(image_node)
                parse_result.edges.append(GraphEdge(source_id=step_id, target_id=image_id, relation="runs_in"))
