"""Synthetic telemetry generator for HoloTrace.

Usage:
  python scripts/simulate.py --rate 20 --duration 60
"""
from __future__ import annotations

import argparse
import random
import time
import urllib.request
import json
import uuid

SERVICES = ["checkout", "auth", "search", "payments"]
METRICS = ["latency_ms", "error_rate", "qps"]


def post(url: str, payload: dict) -> None:
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"content-type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            r.read()
    except Exception as exc:
        print(f"!! {exc}")


def gen_metric() -> dict:
    svc = random.choice(SERVICES)
    name = random.choice(METRICS)
    base = {"latency_ms": 50, "error_rate": 0.01, "qps": 100}[name]
    # 3% chance of an injected anomaly spike
    spike = random.random() < 0.03
    value = base * (random.uniform(0.6, 1.4) if not spike else random.uniform(5, 12))
    return {
        "service": svc,
        "name": name,
        "value": round(value, 4),
        "tags": {"region": random.choice(["us-east-1", "eu-west-1", "ap-south-1"])},
    }


def gen_trace() -> dict:
    svc = random.choice(SERVICES)
    return {
        "trace_id": str(uuid.uuid4()),
        "service": svc,
        "spans": [
            {"op": "http.request", "ms": random.randint(1, 200)},
            {"op": "db.query", "ms": random.randint(1, 80)},
        ],
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--api", default="http://localhost:8000")
    ap.add_argument("--rate", type=int, default=10, help="metrics per second")
    ap.add_argument("--duration", type=int, default=30, help="seconds")
    args = ap.parse_args()

    interval = 1.0 / max(args.rate, 1)
    end = time.time() + args.duration
    n = 0
    while time.time() < end:
        post(f"{args.api}/v1/metrics", gen_metric())
        if random.random() < 0.1:
            post(f"{args.api}/v1/traces", gen_trace())
        n += 1
        time.sleep(interval)
    print(f"sent {n} metrics")


if __name__ == "__main__":
    main()
