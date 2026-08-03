from __future__ import annotations

import sqlite3
from pathlib import Path
from typing import Iterator

from ...core.schema import schema_statements


def get_connection(database_path: Path) -> sqlite3.Connection:
    connection = sqlite3.connect(str(database_path))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON;")
    return connection


def create_sqlite_schema(database_path: Path) -> None:
    database_path.parent.mkdir(parents=True, exist_ok=True)
    with get_connection(database_path) as connection:
        for statement in schema_statements():
            connection.execute(statement)


def connection_context(database_path: Path) -> Iterator[sqlite3.Connection]:
    with get_connection(database_path) as connection:
        yield connection
