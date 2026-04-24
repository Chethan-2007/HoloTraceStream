from __future__ import annotations

import io
import json
import logging
from datetime import datetime, timezone

from minio import Minio
from minio.error import S3Error

from app.core.config import settings
from app.models.schemas import TraceIn

log = logging.getLogger(__name__)


class StorageService:
    def __init__(self) -> None:
        self.client = Minio(
            settings.minio_endpoint,
            access_key=settings.minio_access_key,
            secret_key=settings.minio_secret_key,
            secure=settings.minio_secure,
        )
        self._ensure_bucket()

    def _ensure_bucket(self) -> None:
        try:
            if not self.client.bucket_exists(settings.minio_bucket):
                self.client.make_bucket(settings.minio_bucket)
                log.info("created bucket %s", settings.minio_bucket)
        except S3Error:
            log.exception("bucket init failed")
            raise

    def put_trace(self, trace: TraceIn) -> str:
        ts = datetime.now(timezone.utc)
        key = f"{trace.service}/{ts:%Y/%m/%d}/{trace.trace_id}.json"
        body = json.dumps(trace.model_dump(), default=str).encode("utf-8")
        self.client.put_object(
            bucket_name=settings.minio_bucket,
            object_name=key,
            data=io.BytesIO(body),
            length=len(body),
            content_type="application/json",
        )
        return key

    def get_trace(self, key: str) -> dict:
        resp = self.client.get_object(settings.minio_bucket, key)
        try:
            return json.loads(resp.read())
        finally:
            resp.close()
            resp.release_conn()


_storage: StorageService | None = None


def get_storage() -> StorageService:
    global _storage
    if _storage is None:
        _storage = StorageService()
    return _storage
