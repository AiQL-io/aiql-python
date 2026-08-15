from __future__ import annotations

from datetime import datetime
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class Page(BaseModel, Generic[T]):
    data: list[T] = Field(default_factory=list)
    next_cursor: str | None = None
    has_more: bool = False


class Workspace(BaseModel):
    id: str
    name: str
    description: str | None = None
    created_at: datetime
    updated_at: datetime


class StageTimestamps(BaseModel):
    started_at: datetime | None = None
    completed_at: datetime | None = None
    failed_at: datetime | None = None


class StageProgress(BaseModel):
    completed: int = 0
    total: int = 0
    is_approximate: bool = False
    eta_at: datetime | None = None


class ProcessingState(BaseModel):
    current_step: str | None = None
    percent_complete: float | None = None
    steps: dict[str, StageTimestamps] = Field(default_factory=dict)
    progress: dict[str, StageProgress] = Field(default_factory=dict)


class Ingestion(BaseModel):
    id: str
    url: str
    status: str
    name: str | None = None
    filename: str | None = None
    size: int | None = None
    mime_type: str | None = None
    metadata: dict[str, Any] | None = None
    created_at: datetime | None = None
    updated_at: datetime | None = None
    processing: ProcessingState


class QueryTextStep(BaseModel):
    text: str


class QueryToolStep(BaseModel):
    tool: str


class Query(BaseModel):
    model_config = ConfigDict(extra="allow")

    id: str
    content: str
    output: str | None = None
    steps: list[dict[str, Any]] = Field(default_factory=list)
    status: str


class QuerySource(BaseModel):
    id: str
    filename: str | None = None
    title: str | None = None
    summary: str | None = None
    metadata: dict[str, Any] | None = None
    url: str
    reference_count: int


class Source(BaseModel):
    id: str
    filename: str | None = None
    url: str | None = None
    title: str | None = None
    summary: str | None = None
    pages_count: int = 0
    chunks_count: int = 0
    classes_count: int = 0
    object_properties_count: int = 0
    data_properties_count: int = 0
    nodes_count: int = 0
    relationships_count: int = 0
    created_at: datetime | None = None


class SourceDetail(Source):
    pass


class ChunkPage(BaseModel):
    id: str
    number: int


class SourceChunk(BaseModel):
    id: str
    number: int
    content: str | None = None
    pages: list[ChunkPage] = Field(default_factory=list)


class SourcePage(BaseModel):
    id: str
    page_number: int
    content: str | None = None


class BoundingBox(BaseModel):
    x_min: float
    y_min: float
    x_max: float
    y_max: float


class SourceElement(BaseModel):
    id: str
    type: str | None = None
    content: str | None = None
    bounding_box: BoundingBox | None = None


class GraphNode(BaseModel):
    id: str
    name: str


class GraphRelationship(BaseModel):
    id: str
    name: str
    source: str
    target: str


class SourceGraph(BaseModel):
    nodes: list[GraphNode] = Field(default_factory=list)
    relationships: list[GraphRelationship] = Field(default_factory=list)


class Canvas(BaseModel):
    id: str
    title: str
    description: str | None = None
    created_at: datetime
    updated_at: datetime


class Dashboard(BaseModel):
    id: str
    title: str
    description: str | None = None
    created_at: datetime
    updated_at: datetime


class UserRef(BaseModel):
    id: str
    name: str | None = None
    email: str | None = None
    image: str | None = None


class SourceRef(BaseModel):
    id: str
    title: str | None = None
    filename: str | None = None
    size: int | None = None
    total_pages: int | None = None
    folder_name: str | None = None
    summary: str | None = None
    connector_type: str | None = None
    connector_name: str | None = None


class ChangeResponse(BaseModel):
    id: str
    type: str
    description: str | None = None
    source: SourceRef | None = None
    created_at: datetime
    updated_at: datetime


class CommentResponse(BaseModel):
    id: str
    content: str
    author: UserRef | None = None
    created_at: datetime
    updated_at: datetime


class ReviewResponse(BaseModel):
    id: str
    status: str
    description: str | None = None
    reviewer: UserRef | None = None
    comments: list[CommentResponse] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    changes_requested_at: datetime | None = None
    approved_at: datetime | None = None
    rejected_at: datetime | None = None


class RequestResponse(BaseModel):
    id: str
    title: str
    description: str | None = None
    status: str
    labels: list[str] = Field(default_factory=list)
    author: UserRef | None = None
    assignees: list[UserRef] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime
    opened_at: datetime | None = None
    changes_requested_at: datetime | None = None
    approved_at: datetime | None = None
    rejected_at: datetime | None = None


class RequestDetail(RequestResponse):
    changes: list[ChangeResponse] = Field(default_factory=list)
    reviews: list[ReviewResponse] = Field(default_factory=list)


class SchemaClass(BaseModel):
    name: str
    definition: str | None = None


class SchemaProperty(BaseModel):
    name: str
    definition: str | None = None
    type: str | None = None
    domain: list[str] = Field(default_factory=list)


class SchemaRelationship(BaseModel):
    name: str
    definition: str | None = None
    domain: list[str] = Field(default_factory=list)
    range: list[str] = Field(default_factory=list)


class Schema(BaseModel):
    classes: list[SchemaClass] = Field(default_factory=list)
    properties: list[SchemaProperty] = Field(default_factory=list)
    relationships: list[SchemaRelationship] = Field(default_factory=list)


class ExtractNode(BaseModel):
    id: str
    name: str
    properties: dict[str, Any] = Field(default_factory=dict)


class ExtractRelation(BaseModel):
    id: str
    name: str
    source: str
    target: str


class ExtractResponse(BaseModel):
    nodes: list[ExtractNode] = Field(default_factory=list)
    relationships: list[ExtractRelation] = Field(default_factory=list)


class HealthCheck(BaseModel):
    status: str
    detail: str | None = None


class HealthResponse(BaseModel):
    status: str
    checks: dict[str, HealthCheck] = Field(default_factory=dict)
