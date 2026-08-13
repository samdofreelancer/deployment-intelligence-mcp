import json
import os
import subprocess
import sys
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


def test_cli_serve_stdio_speaks_jsonrpc(tmp_path: Path):
    """`serve` over stdio must respond in JSON-RPC without polluting stdout.

    stdio transport uses stdout exclusively for JSON-RPC messages. Any banner
    or human-readable text on stdout breaks the MCP handshake.
    """
    database = tmp_path / "dimcp.db"
    result = runner.invoke(app, ["index", "--database", str(database), str(_make_repo(tmp_path))])
    assert result.exit_code == 0, result.output

    src = Path(__file__).resolve().parents[1] / "src"
    env = dict(os.environ)
    env["PYTHONPATH"] = str(src) + os.pathsep + env.get("PYTHONPATH", "")

    initialize = {
        "jsonrpc": "2.0",
        "id": 1,
        "method": "initialize",
        "params": {
            "protocolVersion": "2024-11-05",
            "capabilities": {},
            "clientInfo": {"name": "test", "version": "1.0"},
        },
    }
    proc = subprocess.run(
        [
            sys.executable,
            "-m",
            "deployment_intelligence_mcp",
            "serve",
            "--database",
            str(database),
        ],
        input=json.dumps(initialize) + "\n",
        capture_output=True,
        text=True,
        timeout=30,
        env=env,
    )

    stdout_lines = proc.stdout.strip().splitlines()
    assert stdout_lines, f"server produced no stdout output. stderr={proc.stderr!r}"
    response = json.loads(stdout_lines[0])
    assert response["id"] == 1
    assert response["result"]["serverInfo"]["name"].startswith("FastMCP")
    assert "tools" in response["result"]["capabilities"]

