from pathlib import Path

from typer.testing import CliRunner

from deployment_intelligence_mcp.cli import app
from deployment_intelligence_mcp.app import create_query_service
from deployment_intelligence_mcp.adapters.sqlite.database import get_connection


runner = CliRunner()


def test_cli_help_shows_commands():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "index" in result.output
    assert "serve" in result.output


def _make_repo(root: Path) -> Path:
    """Create a minimal repo with a GitHub Actions workflow."""
    repo = root / "sample-repo"
    workflows = repo / ".github" / "workflows"
    workflows.mkdir(parents=True)
    (workflows / "ci.yml").write_text(
        """\
name: CI
on: [push]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run tests
        run: pytest
"""
    )
    return repo


def test_cli_index_builds_workflow_graph(tmp_path: Path):
    repo = _make_repo(tmp_path)
    database = tmp_path / "dimcp.db"

    result = runner.invoke(app, ["index", "--database", str(database), str(repo)])

    assert result.exit_code == 0, result.output
    assert database.exists()

    query_service = create_query_service(database)
    workflows = query_service.list_workflows()
    assert any(workflow.name == "CI" for workflow in workflows)

    with get_connection(database) as connection:
        node_count = connection.execute("SELECT COUNT(*) FROM nodes").fetchone()[0]
        edge_count = connection.execute("SELECT COUNT(*) FROM edges").fetchone()[0]
    assert node_count > 0
    assert edge_count > 0

