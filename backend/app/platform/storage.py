"""Storage backend abstraction for file uploads/downloads.

Supports local filesystem out-of-the-box; S3/MinIO backends can be
implemented by subclassing :class:`StorageBackend`.

Usage::

    from app.platform.storage import local_storage, StorageObject

    obj = await local_storage.upload(upload_file, filename="avatars/user1.png")
    data = await local_storage.download(obj.path)
"""

from __future__ import annotations

import asyncio
import hashlib
import os
import uuid
from abc import ABC, abstractmethod
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from fastapi import UploadFile


@dataclass
class StorageObject:
    """Result of a successful upload."""

    path: str
    url: str
    size_bytes: int
    content_type: str | None = None
    checksum: str | None = None


class StorageBackend(ABC):
    """Abstract storage backend."""

    @abstractmethod
    async def upload(
        self,
        file: UploadFile,
        *,
        path: str | None = None,
        filename: str | None = None,
    ) -> StorageObject:
        """Upload a file and return its storage metadata."""

    @abstractmethod
    async def download(self, path: str) -> bytes:
        """Download a file as raw bytes."""

    @abstractmethod
    async def delete(self, path: str) -> None:
        """Remove a file."""

    @abstractmethod
    def get_url(self, path: str) -> str:
        """Return a URL for accessing the file."""


class LocalStorage(StorageBackend):
    """Local filesystem storage backend.

    Files are stored under *base_dir* and URLs are prefixed with *base_url*.
    """

    def __init__(self, base_dir: str, base_url: str = "/uploads") -> None:
        self._base = Path(base_dir).resolve()
        self._base.mkdir(parents=True, exist_ok=True)
        self._base_url = base_url.rstrip("/")

    async def upload(
        self,
        file: UploadFile,
        *,
        path: str | None = None,
        filename: str | None = None,
    ) -> StorageObject:
        dest_name = filename or (path or f"{uuid.uuid4().hex}_{file.filename}")
        dest_path = self._base / dest_name
        dest_path.parent.mkdir(parents=True, exist_ok=True)

        loop = asyncio.get_event_loop()
        data = await file.read()
        await loop.run_in_executor(None, lambda: dest_path.write_bytes(data))

        checksum = hashlib.sha256(data).hexdigest()

        return StorageObject(
            path=str(dest_name),
            url=f"{self._base_url}/{dest_name}",
            size_bytes=len(data),
            content_type=file.content_type,
            checksum=checksum,
        )

    async def download(self, path: str) -> bytes:
        full = self._base / path
        loop = asyncio.get_event_loop()
        return await loop.run_in_executor(None, full.read_bytes)

    async def delete(self, path: str) -> None:
        full = self._base / path
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, lambda: full.unlink(missing_ok=True))

    def get_url(self, path: str) -> str:
        return f"{self._base_url}/{path.lstrip('/')}"


local_storage = LocalStorage(base_dir=os.getenv("LOCAL_STORAGE_DIR", "uploads"))
