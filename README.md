# deployment-intelligence-mcp

Turn DevOps configuration into a semantic knowledge graph for AI agents.

## Overview

This repository contains the skeleton for a Python-based MCP project that:

- parses DevOps configuration artifacts
- stores semantic graph data in SQLite
- exposes queries through a FastMCP server
- keeps YAML as a secondary implementation detail

## Architecture

Primary abstractions:

- `Workflow`
- `Job`
- `Step`
- `Image`
- `Deployment`
- `Service`

## Commands

```bash
python -m pip install -e .[dev]
```

Run CLI help:

```bash
dimcp --help
```

Index a repository:

```bash
dimcp index /path/to/repo
```

The index command scans GitHub Actions workflows, Kubernetes manifests under `k8s/`, and a root `Dockerfile`, then stores semantic graph nodes and edges in SQLite.

Run the MCP server:

```bash
dimcp serve
```

The server exposes semantic MCP tools such as `list_workflows`, `list_services`, `list_deployments`, and `list_images`.

## Testing

```bash
pytest
```
