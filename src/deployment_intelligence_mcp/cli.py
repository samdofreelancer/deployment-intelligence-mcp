from pathlib import Path

import typer

from .app import create_app, create_index_service
from .adapters.sqlite.database import create_sqlite_schema
from .config import DEFAULT_DATABASE_PATH

app = typer.Typer(help="Deployment Intelligence MCP CLI")

VALID_TRANSPORTS = ("stdio", "http")


@app.command()
def index(repo: Path, database: Path = DEFAULT_DATABASE_PATH):
    """Index a repository into the knowledge graph."""
    create_sqlite_schema(database)
    index_service = create_index_service(database)
    index_service.index_repository(repo)
    typer.echo(f"Indexed repository {repo} into {database}")
    typer.echo(f"Registered parsers: {index_service.registered_parsers()}")


@app.command()
def serve(
    database: Path = DEFAULT_DATABASE_PATH,
    transport: str = typer.Option(
        "stdio",
        help="MCP transport to use: 'stdio' or 'http'",
    ),
    host: str = "127.0.0.1",
    port: int = 8000,
):
    """Run the MCP server."""
    mcp_app = create_app(database)
    transport = transport.lower()
    assert transport in VALID_TRANSPORTS, f"unsupported transport: {transport!r}"
    if transport == "http":
        typer.echo(f"Starting MCP server (http) on http://{host}:{port}", err=True)
        mcp_app.run(transport="http", host=host, port=port)
    else:
        # stdio transport uses stdout exclusively for JSON-RPC; suppress any
        # banner/debug output (FastMCP prints a startup banner by default).
        mcp_app.run(transport="stdio", show_banner=False)
