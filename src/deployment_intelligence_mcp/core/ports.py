from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List

from .models import Deployment, GraphEdge, GraphNode, GraphParseResult, Image, Service, Workflow


class KnowledgeGraphRepository(ABC):
    @abstractmethod
    def save_node(self, node: GraphNode) -> None:
        raise NotImplementedError

    @abstractmethod
    def save_edge(self, edge: GraphEdge) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_workflow(self, workflow_name: str) -> Workflow | None:
        raise NotImplementedError

    @abstractmethod
    def list_workflows(self) -> List[Workflow]:
        raise NotImplementedError

    @abstractmethod
    def list_services(self) -> List[Service]:
        raise NotImplementedError

    @abstractmethod
    def list_deployments(self) -> List[Deployment]:
        raise NotImplementedError

    @abstractmethod
    def list_images(self) -> List[Image]:
        raise NotImplementedError


class Parser(ABC):
    @abstractmethod
    def supports(self, repo_path: Path) -> bool:
        raise NotImplementedError

    @abstractmethod
    def parse(self, repo_path: Path) -> GraphParseResult:
        raise NotImplementedError
