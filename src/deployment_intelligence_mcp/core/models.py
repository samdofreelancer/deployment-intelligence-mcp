from __future__ import annotations

import json
from enum import Enum
from typing import Any

from pydantic import BaseModel, Field


class NodeType(str, Enum):
    WORKFLOW = "workflow"
    JOB = "job"
    STEP = "step"
    IMAGE = "image"
    DEPLOYMENT = "deployment"
    SERVICE = "service"


class GraphNode(BaseModel):
    id: str
    type: NodeType
    name: str
    description: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class GraphEdge(BaseModel):
    source_id: str
    target_id: str
    relation: str
    metadata: dict[str, Any] = Field(default_factory=dict)


class GraphParseResult(BaseModel):
    nodes: list[GraphNode] = Field(default_factory=list)
    edges: list[GraphEdge] = Field(default_factory=list)


class Workflow(BaseModel):
    id: str
    name: str
    description: str | None = None


class Job(BaseModel):
    id: str
    workflow_id: str
    name: str
    description: str | None = None


class Step(BaseModel):
    id: str
    job_id: str
    name: str
    command: str | None = None
    image: str | None = None


class Image(BaseModel):
    id: str
    name: str
    tag: str | None = None
    source: str | None = None


class Service(BaseModel):
    id: str
    name: str
    type: str | None = None
    deployment_id: str | None = None
    metadata: dict[str, Any] = Field(default_factory=dict)


class Deployment(BaseModel):
    id: str
    name: str
    cluster: str | None = None
    namespace: str | None = None
