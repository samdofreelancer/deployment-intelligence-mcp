# deployment-intelligence-mcp

Turn DevOps configuration into a semantic knowledge graph for AI agents.

## Overview

`deployment-intelligence-mcp` is a Python project that converts DevOps artifacts into a SQLite-backed semantic graph.
The project is built for MCP agents to query infrastructure and CI/CD structure without exposing raw YAML as the primary abstraction.

## What is implemented

- Parser layer skeleton for:
  - GitHub Actions workflows
  - Kubernetes manifests under `k8s/`
  - root `Dockerfile`
- SQLite knowledge graph persistence layer
- Semantic abstractions:
  - `Workflow`, `Job`, `Step`, `Image`, `Deployment`, `Service`
- Query layer exposing semantic operations
- FastMCP server with typed tools
- Typer-based CLI with `index` and `serve`
- pytest coverage for core components

## Supported artifact sources

- `.github/workflows/*.yml` and `.github/workflows/*.yaml`
- `k8s/**/*.yml` and `k8s/**/*.yaml`
- `Dockerfile` at the repository root

## CLI commands

Install dependencies:

```bash
python -m pip install -e .[dev]
```

Show CLI help:

```bash
dimcp --help
```

Index a repository:

```bash
dimcp index /path/to/repo
```

Run the MCP server:

```bash
dimcp serve
```

## MCP tools

The MCP server exposes the following semantic tools:

- `list_workflows`
- `get_workflow`
- `list_services`
- `list_deployments`
- `list_images`

## Design principles

- YAML is an implementation detail, not the API
- Parsers are replaceable and modular
- Graph data is stored in SQLite for portability
- Service and query layers expose intent rather than raw file content

## Testing

Run the test suite:

```bash
pytest -q
```
