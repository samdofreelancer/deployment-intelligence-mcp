from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path

from ..core.models import GraphParseResult


class BaseParser(ABC):
    @abstractmethod
    def supports(self, repo_path: Path) -> bool:
        """Return True when this parser applies to the repository path."""
        raise NotImplementedError

    @abstractmethod
    def parse(self, repo_path: Path) -> GraphParseResult:
        """Parse the repository and produce semantic graph nodes and edges."""
        raise NotImplementedError
