from __future__ import annotations

from typing import TYPE_CHECKING

try:
    from fastmcp import FastMCP
except ImportError:  # pragma: no cover
    FastMCP = None  # type: ignore

if TYPE_CHECKING:
    from ...query.service import QueryService


def create_mcp_app(query_service: "QueryService", repository) -> "FastMCP":
    if FastMCP is None:
        raise RuntimeError("FastMCP is required to create the MCP server.")

    app = FastMCP()

    @app.tool("list_workflows")
    def list_workflows() -> list[dict]:
        return [workflow.model_dump() for workflow in query_service.list_workflows()]

    @app.tool("get_workflow")
    def get_workflow(name: str) -> dict | None:
        workflow = query_service.get_workflow(name)
        return workflow.model_dump() if workflow else None

    @app.tool("list_services")
    def list_services() -> list[dict]:
        return [service.model_dump() for service in query_service.list_services()]

    @app.tool("list_deployments")
    def list_deployments() -> list[dict]:
        return [deployment.model_dump() for deployment in query_service.list_deployments()]

    @app.tool("list_images")
    def list_images() -> list[dict]:
        return [image.model_dump() for image in query_service.list_images()]

    return app
