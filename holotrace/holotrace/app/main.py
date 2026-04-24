from __future__ import annotations

import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import router
from app.core.config import settings
from app.core.logging import configure_logging
from app.services.influx import get_influx
from app.services.storage import get_storage

configure_logging()
log = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(_: FastAPI):
    log.info("starting %s", settings.app_name)
    # Eagerly init clients so we fail fast if config is wrong
    get_influx()
    get_storage()
    yield
    log.info("shutting down")
    get_influx().close()


app = FastAPI(
    title="HoloTrace",
    description="Distributed Cloud Telemetry Aggregator with Anomaly Projection",
    version="1.0.0",
    lifespan=lifespan,
)
app.include_router(router)


@app.get("/")
def root() -> dict:
    return {
        "service": "HoloTrace",
        "docs": "/docs",
        "health": "/v1/health",
    }
