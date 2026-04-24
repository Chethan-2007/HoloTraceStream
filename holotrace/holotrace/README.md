# HoloTrace — Distributed Cloud Telemetry Aggregator with Anomaly Projection

Cloud-native telemetry pipeline:
- **FastAPI** ingestion + query API
- **InfluxDB 2.x** for time-series metrics
- **MinIO** (S3-compatible) for trace blobs
- **scikit-learn** IsolationForest for online anomaly detection
- **Grafana** preconfigured with an InfluxDB datasource

## Quick start

```bash
docker compose up -d --build
# wait ~20s for InfluxDB + MinIO to initialize
docker compose logs -f api
```

Endpoints:
- API:       http://localhost:8000  (Swagger at /docs)
- InfluxDB:  http://localhost:8086  (user: admin / pass: adminadmin)
- MinIO:     http://localhost:9001  (user: minioadmin / pass: minioadmin)
- Grafana:   http://localhost:3000  (user: admin / pass: admin)

## Send telemetry

```bash
# Single metric
curl -X POST http://localhost:8000/v1/metrics \
  -H 'content-type: application/json' \
  -d '{"service":"checkout","name":"latency_ms","value":42.7,"tags":{"region":"eu-west-1"}}'

# Trace blob
curl -X POST http://localhost:8000/v1/traces \
  -H 'content-type: application/json' \
  -d '{"trace_id":"t-123","service":"checkout","spans":[{"op":"db.query","ms":12}]}'

# Run anomaly scan (last N points per service/metric)
curl -X POST 'http://localhost:8000/v1/anomalies/scan?service=checkout&metric=latency_ms&window=200'
```

## Simulate load

```bash
python scripts/simulate.py --rate 20 --duration 60
```

## Architecture

```
clients ──► FastAPI ──► InfluxDB (metrics)
                  └──► MinIO     (trace JSON blobs)
                  └──► IsolationForest (anomaly projection)
Grafana ──► InfluxDB
```
