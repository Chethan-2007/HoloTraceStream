"""Anomaly projection using IsolationForest.

Lightweight: trained per call on the recent window so it adapts to drift.
For production, swap in a scheduled trainer + persisted model in MinIO.
"""
from __future__ import annotations

from datetime import datetime

import numpy as np
from sklearn.ensemble import IsolationForest

from app.core.config import settings
from app.models.schemas import AnomalyPoint, AnomalyReport


def detect_anomalies(
    service: str,
    metric: str,
    series: list[tuple[datetime, float]],
) -> AnomalyReport:
    if len(series) < settings.anomaly_min_points:
        return AnomalyReport(
            service=service, metric=metric, window=len(series), anomalies=0, points=[]
        )

    times = [t for t, _ in series]
    values = np.array([v for _, v in series], dtype=float).reshape(-1, 1)

    model = IsolationForest(
        n_estimators=120,
        contamination=settings.anomaly_contamination,
        random_state=42,
    )
    model.fit(values)
    raw_scores = model.score_samples(values)  # higher = more normal
    preds = model.predict(values)             # -1 anomaly, 1 normal

    # normalize score to [0,1] where 1 = most anomalous
    s_min, s_max = float(raw_scores.min()), float(raw_scores.max())
    spread = s_max - s_min or 1.0
    norm = 1.0 - (raw_scores - s_min) / spread

    points = [
        AnomalyPoint(
            timestamp=times[i],
            value=float(values[i, 0]),
            score=float(norm[i]),
            is_anomaly=bool(preds[i] == -1),
        )
        for i in range(len(series))
    ]
    return AnomalyReport(
        service=service,
        metric=metric,
        window=len(series),
        anomalies=int((preds == -1).sum()),
        points=points,
    )
