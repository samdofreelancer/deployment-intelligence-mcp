"""Verify MCP tools end-to-end against a real indexed database.

Two verification paths:
  1. In-process: call the tool functions registered on the FastMCP app.
  2. Real MCP protocol: spawn `dimcp serve` over stdio and call tools
     through the official MCP Python SDK client (same path an AI agent uses).
"""
import asyncio
import json
import sys
from pathlib import Path

WORKSPACE = Path(__file__).resolve().parent

from deployment_intelligence_mcp.app import create_app  # noqa: E402


def verify_in_process():
    print("=" * 60)
    print("PATH 1: In-process call via FastMCP app (no network)")
    print("=" * 60)
    mcp_app = create_app(WORKSPACE / "dimcp.db")

    async def run():
        tools = await mcp_app.list_tools()
        print(f"Registered tools ({len(tools)}):")
        for tool in tools:
            print(f"  - {tool.name}: {tool.description or '(no description)'}")

        # Call every tool the way an agent would.
        results = {
            "list_workflows": {},
            "get_workflow": {"name": "CI Pipeline"},
            "list_services": {},
            "list_deployments": {},
            "list_images": {},
        }
        for name, args in results.items():
            resp = await mcp_app.call_tool(name, args)
            # FastMCP returns a list of Content blocks. Note: empty results
            # (e.g. an empty list) come back with content: [] -> treat as "[]".
            content = "".join(
                c.text if hasattr(c, "text") else str(c) for c in resp.content
            ) or "[]"
            data = json.loads(content)
            print(f"\n[{name}] -> {len(data) if isinstance(data, list) else data}")

    asyncio.run(run())


async def verify_over_stdio():
    print("\n" + "=" * 60)
    print("PATH 2: Real MCP protocol over stdio (same as an AI agent)")
    print("=" * 60)
    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    server = StdioServerParameters(
        command=sys.executable,
        args=["-m", "deployment_intelligence_mcp", "serve", "--database", str(WORKSPACE / "dimcp.db")],
        cwd=str(WORKSPACE),
    )

    async with stdio_client(server) as (read, write):
        async with ClientSession(read, write) as session:
            init = await session.initialize()
            print(f"Negotiated protocol {init.protocolVersion} | server: {init.serverInfo.name} {init.serverInfo.version}")

            listed = await session.list_tools()
            names = [t.name for t in listed.tools]
            print(f"Tools advertised by server ({len(names)}): {sorted(names)}")

            for name in ["list_workflows", "get_workflow", "list_images"]:
                args = {"name": "CI Pipeline"} if name == "get_workflow" else {}
                result = await session.call_tool(name, args)
                text = "".join(c.text for c in result.content if hasattr(c, "text"))
                data = json.loads(text)
                n = len(data) if isinstance(data, list) else "1 obj"
                print(f"[{name}] -> OK ({n})\n    sample: {json.dumps(data[0] if isinstance(data, list) else data, ensure_ascii=False)[:120]}")


if __name__ == "__main__":
    verify_in_process()
    asyncio.run(verify_over_stdio())
    print("\nALL CHECKS PASSED ✔")