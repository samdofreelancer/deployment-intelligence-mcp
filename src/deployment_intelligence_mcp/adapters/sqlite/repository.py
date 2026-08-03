from __future__ import annotations

import json
from pathlib import Path
from typing import List

from ...core.models import Deployment, GraphEdge, GraphNode, Image, Service, Workflow
from ...core.ports import KnowledgeGraphRepository
from .database import get_connection


class SQLiteKnowledgeGraphRepository(KnowledgeGraphRepository):
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def save_node(self, node: GraphNode) -> None:
        with get_connection(self.database_path) as connection:
            connection.execute(
                "INSERT OR REPLACE INTO nodes (id, type, name, description, metadata) VALUES (?, ?, ?, ?, ?)",
                (node.id, node.type.value, node.name, node.description, json.dumps(node.metadata)),
            )
            connection.commit()

    def save_edge(self, edge: GraphEdge) -> None:
        with get_connection(self.database_path) as connection:
            connection.execute(
                "INSERT INTO edges (source_id, target_id, relation, metadata) VALUES (?, ?, ?, ?)",
                (edge.source_id, edge.target_id, edge.relation, json.dumps(edge.metadata)),
            )
            connection.commit()

    def get_workflow(self, workflow_name: str) -> Workflow | None:
        with get_connection(self.database_path) as connection:
            result = connection.execute(
                "SELECT id, name, description FROM nodes WHERE type = ? AND name = ?",
                ("workflow", workflow_name),
            ).fetchone()
            if result is None:
                return None
            return Workflow(id=result["id"], name=result["name"], description=result["description"])

    def list_workflows(self) -> List[Workflow]:
        with get_connection(self.database_path) as connection:
            rows = connection.execute(
                "SELECT id, name, description FROM nodes WHERE type = ?",
                ("workflow",),
            ).fetchall()
            return [Workflow(id=row["id"], name=row["name"], description=row["description"]) for row in rows]

    def list_services(self) -> List[Service]:
        with get_connection(self.database_path) as connection:
            rows = connection.execute(
                "SELECT id, name, metadata FROM nodes WHERE type = ?",
                ("service",),
            ).fetchall()
            services: List[Service] = []
            for row in rows:
                metadata = json.loads(row["metadata"])
                services.append(Service(id=row["id"], name=row["name"], metadata=metadata))
            return services

    def list_deployments(self) -> List[Deployment]:
        with get_connection(self.database_path) as connection:
            rows = connection.execute(
                "SELECT id, name, metadata FROM nodes WHERE type = ?",
                ("deployment",),
            ).fetchall()
            deployments: List[Deployment] = []
            for row in rows:
                metadata = json.loads(row["metadata"])
                deployments.append(
                    Deployment(
                        id=row["id"],
                        name=row["name"],
                        cluster=metadata.get("cluster"),
                        namespace=metadata.get("namespace"),
                    )
                )
            return deployments

    def list_images(self) -> List[Image]:
        with get_connection(self.database_path) as connection:
            rows = connection.execute(
                "SELECT id, name, metadata FROM nodes WHERE type = ?",
                ("image",),
            ).fetchall()
            images: List[Image] = []
            for row in rows:
                metadata = json.loads(row["metadata"])
                images.append(
                    Image(
                        id=row["id"],
                        name=row["name"],
                        tag=metadata.get("tag"),
                        source=metadata.get("source"),
                    )
                )
            return images
