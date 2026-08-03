from __future__ import annotations

import re
from pathlib import Path

from .base import BaseParser
from ..core.models import GraphEdge, GraphNode, GraphParseResult, NodeType
from ..core.utils import normalize_identifier


FROM_PATTERN = re.compile(r"^FROM\s+(?P<image>[^\s]+)(?:\s+AS\s+(?P<alias>\S+))?", re.IGNORECASE)


class DockerfileParser(BaseParser):
    def supports(self, repo_path: Path) -> bool:
        return (repo_path / "Dockerfile").exists()

    def parse(self, repo_path: Path) -> GraphParseResult:
        dockerfile_path = repo_path / "Dockerfile"
        parse_result = GraphParseResult()

        with dockerfile_path.open("r", encoding="utf-8") as handle:
            for line in handle:
                match = FROM_PATTERN.match(line.strip())
                if not match:
                    continue

                image_name = match.group("image")
                alias = match.group("alias")
                image_id = f"image:{normalize_identifier(image_name)}"
                metadata = {"source": str(dockerfile_path)}
                if alias:
                    metadata["stage"] = alias

                parse_result.nodes.append(
                    GraphNode(
                        id=image_id,
                        type=NodeType.IMAGE,
                        name=image_name,
                        metadata=metadata,
                    )
                )

                if alias:
                    stage_id = f"image-stage:{normalize_identifier(alias)}"
                    parse_result.nodes.append(
                        GraphNode(
                            id=stage_id,
                            type=NodeType.STEP,
                            name=alias,
                            description="Docker build stage",
                            metadata={"dockerfile": str(dockerfile_path)},
                        )
                    )
                    parse_result.edges.append(
                        GraphEdge(source_id=stage_id, target_id=image_id, relation="builds_from")
                    )

        return parse_result
