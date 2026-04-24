from __future__ import annotations

import logging

from fastapi import APIRouter, HTTPException, Query

from app.ml.anomaly import detect_anomalies
from app.models.schemas import (
    AnomalyReport,
    MetricBatch,
    MetricIn,
    TraceIn,
)
from app.services.influx import get_influx
from app.services.storage import get_storage

log = logging.getLogger(__name__)
router = APIRouter(prefix="/v1")


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/metrics", status_code=202)
def ingest_metric(metric: MetricIn) -> dict:
    written = get_influx().write_metrics([metric])
    return {"accepted": written}


@router.post("/metrics/batch", status_code=202)
def ingest_metric_batch(batch: MetricBatch) -> dict:
    written = get_influx().write_metrics(batch.metrics)
    return {"accepted": written}


@router.post("/traces", status_code=201)
def ingest_trace(trace: TraceIn) -> dict:
    key = get_storage().put_trace(trace)
    return {"trace_id": trace.trace_id, "object_key": key}


@router.get("/traces/{service}/{year}/{month}/{day}/{trace_id}")
def get_trace(service: str, year: str, month: str, day: str, trace_id: str) -> dict:
    key = f"{service}/{year}/{month}/{day}/{trace_id}.json"
    try:
        return get_storage().get_trace(key)
    except Exception as exc:
        raise HTTPException(status_code=404, detail=f"trace not found: {exc}") from exc


@router.post("/anomalies/scan", response_model=AnomalyReport)
def anomaly_scan(
    service: str = Query(..., min_length=1),
    metric: str = Query(..., min_length=1),
    window: int = Query(200, ge=10, le=5000),
) -> AnomalyReport:
    series = get_influx().fetch_recent(service, metric, window=window)
    return detect_anomalies(service, metric, series)
