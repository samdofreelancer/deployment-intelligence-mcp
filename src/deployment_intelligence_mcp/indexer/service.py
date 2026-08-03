from __future__ import annotations

from pathlib import Path
from typing import Iterable

from ..core.ports import KnowledgeGraphRepository, Parser


class IndexService:
    def __init__(self, repository: KnowledgeGraphRepository, parsers: Iterable[Parser]) -> None:
        self.repository = repository
        self.parsers = list(parsers)

    def index_repository(self, repo_path: Path) -> None:
        """Index a repository by delegating to supported parsers."""
        for parser in self.parsers:
            if parser.supports(repo_path):
                parse_result = parser.parse(repo_path)
                for node in parse_result.nodes:
                    self.repository.save_node(node)
                for edge in parse_result.edges:
                    self.repository.save_edge(edge)

    def registered_parsers(self) -> list[str]:
        return [parser.__class__.__name__ for parser in self.parsers]
