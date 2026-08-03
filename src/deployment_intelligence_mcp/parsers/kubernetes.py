from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from .base import BaseParser
from ..core.models import GraphEdge, GraphNode, GraphParseResult, NodeType
from ..core.utils import normalize_identifier


class KubernetesParser(BaseParser):
    def supports(self, repo_path: Path) -> bool:
        manifests_dir = repo_path / "k8s"
        return manifests_dir.exists() and manifests_dir.is_dir()

    def parse(self, repo_path: Path) -> GraphParseResult:
        manifests_dir = repo_path / "k8s"
        parse_result = GraphParseResult()
        deployment_labels: dict[str, dict[str, str]] = {}
        pending_services: list[tuple[dict[str, Any], str]] = []

        for manifest_file in sorted(manifests_dir.rglob("*.yml")) + sorted(manifests_dir.rglob("*.yaml")):
            with manifest_file.open("r", encoding="utf-8") as handle:
                documents = list(yaml.safe_load_all(handle))

            for document in documents:
                if not isinstance(document, dict):
                    continue

                kind = str(document.get("kind", "")).lower()
                metadata = document.get("metadata", {}) or {}
                name = metadata.get("name")
                namespace = metadata.get("namespace") or "default"
                if not name:
                    continue

                resource_id = normalize_identifier(f"{kind}:{namespace}:{name}")
                if kind == "deployment":
                    deployment_id = f"deployment:{resource_id}"
                    parse_result.nodes.append(
                        GraphNode(
                            id=deployment_id,
                            type=NodeType.DEPLOYMENT,
                            name=name,
                            metadata={"namespace": namespace, "source": str(manifest_file), **metadata},
                        )
                    )
                    labels = self._extract_labels(document)
                    deployment_labels[deployment_id] = labels
                    self._collect_pod_images(document, parse_result, deployment_id)

                elif kind == "service":
                    service_id = f"service:{resource_id}"
                    parse_result.nodes.append(
                        GraphNode(
                            id=service_id,
                            type=NodeType.SERVICE,
                            name=name,
                            metadata={"namespace": namespace, "selector": document.get("spec", {}).get("selector"), "source": str(manifest_file)},
                        )
                    )
                    pending_services.append((document, service_id))

        for service_document, service_id in pending_services:
            self._link_service_to_deployment(service_document, parse_result, deployment_labels, service_id)

        return parse_result

    def _extract_labels(self, document: dict[str, Any]) -> dict[str, str]:
        return document.get("spec", {}).get("template", {}).get("metadata", {}).get("labels", {}) or {}

    def _collect_pod_images(self, document: dict[str, Any], parse_result: GraphParseResult, deployment_id: str) -> None:
        containers = document.get("spec", {}).get("template", {}).get("spec", {}).get("containers", []) or []
        for container in containers:
            image_name = container.get("image")
            if not image_name:
                continue
            image_id = f"image:{normalize_identifier(image_name)}"
            parse_result.nodes.append(
                GraphNode(
                    id=image_id,
                    type=NodeType.IMAGE,
                    name=image_name,
                    metadata={"source_type": "kubernetes", "deployment": deployment_id},
                )
            )
            parse_result.edges.append(GraphEdge(source_id=deployment_id, target_id=image_id, relation="contains"))

    def _link_service_to_deployment(
        self,
        document: dict[str, Any],
        parse_result: GraphParseResult,
        deployment_labels: dict[str, dict[str, str]],
        service_id: str,
    ) -> None:
        service_selector = document.get("spec", {}).get("selector", {}) or {}
        for deployment_id, labels in deployment_labels.items():
            if service_selector and service_selector.items() <= labels.items():
                parse_result.edges.append(GraphEdge(source_id=service_id, target_id=deployment_id, relation="routes_to"))
