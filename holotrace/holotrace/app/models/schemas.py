from datetime import datetime
from typing import Any

from pydantic import BaseModel, Field


class MetricIn(BaseModel):
    service: str = Field(min_length=1, max_length=128)
    name: str = Field(min_length=1, max_length=128)
    value: float
    tags: dict[str, str] = Field(default_factory=dict)
    timestamp: datetime | None = None


class MetricBatch(BaseModel):
    metrics: list[MetricIn] = Field(min_length=1, max_length=5000)


class TraceIn(BaseModel):
    trace_id: str = Field(min_length=1, max_length=128)
    service: str = Field(min_length=1, max_length=128)
    spans: list[dict[str, Any]]
    metadata: dict[str, Any] = Field(default_factory=dict)


class AnomalyPoint(BaseModel):
    timestamp: datetime
    value: float
    score: float
    is_anomaly: bool


class AnomalyReport(BaseModel):
    service: str
    metric: str
    window: int
    anomalies: int
    points: list[AnomalyPoint]
