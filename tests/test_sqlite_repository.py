import json
from pathlib import Path

from deployment_intelligence_mcp.adapters.sqlite.database import create_sqlite_schema, get_connection
from deployment_intelligence_mcp.adapters.sqlite.repository import SQLiteKnowledgeGraphRepository
from deployment_intelligence_mcp.core.models import GraphNode, NodeType


def test_sqlite_schema_and_save_node(tmp_path: Path):
    db_path = tmp_path / "dimcp.db"
    create_sqlite_schema(db_path)
    repository = SQLiteKnowledgeGraphRepository(db_path)

    node = GraphNode(id="workflow-1", type=NodeType.WORKFLOW, name="ci", description="CI workflow")
    repository.save_node(node)

    with get_connection(db_path) as connection:
        row = connection.execute("SELECT id, type, name, description, metadata FROM nodes WHERE id = ?", (node.id,)).fetchone()

    assert row is not None
    assert row["id"] == "workflow-1"
    assert row["type"] == "workflow"
    assert row["name"] == "ci"
    assert json.loads(row["metadata"]) == {}
