from pathlib import Path
from typing import List

from .adapters.mcp.server import create_mcp_app
from .adapters.sqlite.repository import SQLiteKnowledgeGraphRepository
from .core.models import GraphNode
from .indexer.service import IndexService
from .parsers.dockerfile import DockerfileParser
from .parsers.github_actions import GitHubActionsParser
from .parsers.kubernetes import KubernetesParser
from .query.service import QueryService
from .adapters.sqlite.database import create_sqlite_schema


def create_sqlite_repository(database_path: Path) -> SQLiteKnowledgeGraphRepository:
    return SQLiteKnowledgeGraphRepository(database_path)


def create_index_service(database_path: Path, parsers: List = None) -> IndexService:
    repository = create_sqlite_repository(database_path)
    parser_list = parsers or [
        GitHubActionsParser(),
        KubernetesParser(),
        DockerfileParser(),
    ]
    return IndexService(repository=repository, parsers=parser_list)


def create_query_service(database_path: Path) -> QueryService:
    repository = create_sqlite_repository(database_path)
    return QueryService(repository=repository)


def create_app(database_path: Path):
    repository = create_sqlite_repository(database_path)
    query_service = create_query_service(database_path)
    return create_mcp_app(query_service=query_service, repository=repository)
