from typer.testing import CliRunner

from deployment_intelligence_mcp.cli import app


runner = CliRunner()


def test_cli_help_shows_commands():
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "index" in result.output
    assert "serve" in result.output
