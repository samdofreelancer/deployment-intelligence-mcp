from pathlib import Path

import typer

from .app import create_app
from .adapters.sqlite.database import create_sqlite_schema
from .config import DEFAULT_DATABASE_PATH

app = typer.Typer(help="Deployment Intelligence MCP CLI")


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
    host: str = "127.0.0.1",
    port: int = 8000,
):
    """Run the MCP server."""
    mcp_app = create_app(database)
    typer.echo(f"Starting MCP server on http://{host}:{port}")
    mcp_app.run(host=host, port=port)
