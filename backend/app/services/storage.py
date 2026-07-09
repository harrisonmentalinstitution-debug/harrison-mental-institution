"""Object storage abstraction — S3/R2 when configured, local disk otherwise."""
from __future__ import annotations

import os
import uuid
from pathlib import Path

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger("app.storage")


class StorageService:
    def __init__(self) -> None:
        self.use_s3 = bool(settings.S3_ACCESS_KEY_ID and settings.S3_BUCKET and settings.S3_ENDPOINT_URL)
        self._client = None
        if self.use_s3:
            import boto3

            self._client = boto3.client(
                "s3",
                endpoint_url=settings.S3_ENDPOINT_URL,
                region_name=settings.S3_REGION,
                aws_access_key_id=settings.S3_ACCESS_KEY_ID,
                aws_secret_access_key=settings.S3_SECRET_ACCESS_KEY,
            )
        else:
            Path(settings.LOCAL_MEDIA_DIR).mkdir(parents=True, exist_ok=True)

    def save(self, data: bytes, filename: str, content_type: str, folder: str = "uploads") -> str:
        safe_name = f"{folder}/{uuid.uuid4().hex}_{os.path.basename(filename)}"
        if self.use_s3 and self._client:
            self._client.put_object(
                Bucket=settings.S3_BUCKET,
                Key=safe_name,
                Body=data,
                ContentType=content_type,
            )
            base = settings.S3_PUBLIC_BASE_URL or f"{settings.S3_ENDPOINT_URL}/{settings.S3_BUCKET}"
            return f"{base}/{safe_name}"

        path = Path(settings.LOCAL_MEDIA_DIR) / safe_name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        return f"/media/{safe_name}"

    def delete(self, url: str) -> None:
        try:
            if self.use_s3 and self._client:
                key = url.split(f"{settings.S3_BUCKET}/", 1)[-1]
                self._client.delete_object(Bucket=settings.S3_BUCKET, Key=key)
            elif url.startswith("/media/"):
                p = Path(settings.LOCAL_MEDIA_DIR) / url[len("/media/") :]
                p.unlink(missing_ok=True)
        except Exception as exc:  # noqa: BLE001
            logger.warning("Failed to delete %s: %s", url, exc)


storage = StorageService()
