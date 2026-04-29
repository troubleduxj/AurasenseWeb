"""S3-compatible storage backend (AWS S3, MinIO, etc.).

Requires ``boto3`` package (``pip install boto3``).
"""

from __future__ import annotations

import asyncio
import hashlib
from typing import Any

from fastapi import UploadFile

from app.platform.storage import StorageBackend, StorageObject


class S3Storage(StorageBackend):
    """S3-compatible storage using ``boto3``."""

    def __init__(
        self,
        bucket: str,
        endpoint_url: str | None = None,
        access_key: str | None = None,
        secret_key: str | None = None,
        region: str = "us-east-1",
        base_url: str | None = None,
    ) -> None:
        import boto3

        session = boto3.session.Session()
        self._client = session.client(
            "s3",
            region_name=region,
            endpoint_url=endpoint_url,
            aws_access_key_id=access_key,
            aws_secret_access_key=secret_key,
        )
        self._bucket = bucket
        self._base_url = (base_url or endpoint_url or "").rstrip("/")

    async def upload(
        self,
        file: UploadFile,
        *,
        path: str | None = None,
        filename: str | None = None,
    ) -> StorageObject:
        key = path or filename or file.filename or "unnamed"
        data = await file.read()
        checksum = hashlib.sha256(data).hexdigest()

        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: self._client.put_object(
                Bucket=self._bucket,
                Key=key,
                Body=data,
                ContentType=file.content_type or "application/octet-stream",
            ),
        )

        url = f"{self._base_url}/{self._bucket}/{key}" if self._base_url else key
        return StorageObject(
            path=key,
            url=url,
            size_bytes=len(data),
            content_type=file.content_type,
            checksum=checksum,
        )

    async def download(self, path: str) -> bytes:
        loop = asyncio.get_event_loop()
        response: dict[str, Any] = await loop.run_in_executor(
            None,
            lambda: self._client.get_object(Bucket=self._bucket, Key=path),
        )
        return response["Body"].read()

    async def delete(self, path: str) -> None:
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(
            None,
            lambda: self._client.delete_object(Bucket=self._bucket, Key=path),
        )

    def get_url(self, path: str) -> str:
        if self._base_url:
            return f"{self._base_url}/{self._bucket}/{path.lstrip('/')}"
        return path
