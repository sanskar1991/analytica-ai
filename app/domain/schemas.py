from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field


class ColumnProfileSchema(BaseModel):
    name: str
    dtype: str
    semantic_type: str

    non_null_count: int
    null_count: int
    unique_count: int
    sample_values: list[Any] = Field(default_factory=list)

    min_value: Optional[float] = None
    max_value: Optional[float] = None
    mean_value: Optional[float] = None

    avg_length: Optional[float] = None
    top_values: Optional[list[tuple[str, int]]] = None


class DatasetMetadataSchema(BaseModel):
    dataset_id: str
    original_filename: str
    n_rows: int
    n_cols: int
    columns: list[ColumnProfileSchema] = Field(default_factory=list)
    summary: str = ""
    tags: list[str] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class DatasetCreateResponse(BaseModel):
    dataset_id: str
    message: str = "Dataset registered successfully."


class ChartSpecSchema(BaseModel):
    chart_type: str  # line/bar/scatter/histogram/box
    x: Optional[str] = None
    y: Optional[str] = None
    group_by: Optional[str] = None
    aggregation: Optional[str] = None
    title: Optional[str] = None


class AskRequest(BaseModel):
    dataset_id: str
    question: str
    # Keep it simple; later we can add chat history, user preferences, etc.
    include_chart: bool = True


class AskResponse(BaseModel):
    dataset_id: str
    answer: str
    assumptions: list[str] = Field(default_factory=list)
    computed: dict[str, Any] = Field(default_factory=dict)
    chart_path: Optional[str] = None
    confidence: Optional[float] = None
    citations: list[dict[str, Any]] = Field(default_factory=list)


class ErrorResponse(BaseModel):
    code: str
    message: str
    details: Optional[dict[str, Any]] = None
