from __future__ import annotations

import logging
from datetime import datetime, timezone
from typing import Iterable

from influxdb_client import InfluxDBClient, Point, WritePrecision
from influxdb_client.client.write_api import SYNCHRONOUS

from app.core.config import settings
from app.models.schemas import MetricIn

log = logging.getLogger(__name__)


class InfluxService:
    def __init__(self) -> None:
        self._client = InfluxDBClient(
            url=settings.influx_url,
            token=settings.influx_token,
            org=settings.influx_org,
            timeout=10_000,
        )
        self._write = self._client.write_api(write_options=SYNCHRONOUS)
        self._query = self._client.query_api()

    def close(self) -> None:
        try:
            self._write.close()
            self._client.close()
        except Exception:  # pragma: no cover
            log.exception("influx close failed")

    def write_metrics(self, metrics: Iterable[MetricIn]) -> int:
        points: list[Point] = []
        for m in metrics:
            ts = m.timestamp or datetime.now(timezone.utc)
            p = (
                Point(m.name)
                .tag("service", m.service)
                .field("value", float(m.value))
                .time(ts, WritePrecision.NS)
            )
            for k, v in m.tags.items():
                p = p.tag(k, str(v))
            points.append(p)
        self._write.write(bucket=settings.influx_bucket, record=points)
        return len(points)

    def fetch_recent(
        self, service: str, metric: str, window: int = 200
    ) -> list[tuple[datetime, float]]:
        # window = max number of points (look back 24h, then take last N)
        flux = f'''
from(bucket: "{settings.influx_bucket}")
  |> range(start: -24h)
  |> filter(fn: (r) => r._measurement == "{metric}")
  |> filter(fn: (r) => r.service == "{service}")
  |> filter(fn: (r) => r._field == "value")
  |> sort(columns: ["_time"], desc: false)
  |> tail(n: {int(window)})
'''
        tables = self._query.query(flux)
        out: list[tuple[datetime, float]] = []
        for table in tables:
            for rec in table.records:
                out.append((rec.get_time(), float(rec.get_value())))
        return out


_service: InfluxService | None = None


def get_influx() -> InfluxService:
    global _service
    if _service is None:
        _service = InfluxService()
    return _service
