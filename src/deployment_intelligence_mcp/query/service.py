from __future__ import annotations

from typing import List

from ..core.models import Deployment, Image, Service, Workflow
from ..core.ports import KnowledgeGraphRepository


class QueryService:
    def __init__(self, repository: KnowledgeGraphRepository) -> None:
        self.repository = repository

    def list_workflows(self) -> List[Workflow]:
        return self.repository.list_workflows()

    def get_workflow(self, name: str) -> Workflow | None:
        return self.repository.get_workflow(name)

    def list_services(self) -> List[Service]:
        return self.repository.list_services()

    def list_deployments(self) -> List[Deployment]:
        return self.repository.list_deployments()

    def list_images(self) -> List[Image]:
        return self.repository.list_images()
