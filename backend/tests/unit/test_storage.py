"""Tests for the storage backend abstraction."""

from __future__ import annotations

import tempfile
from io import BytesIO
from pathlib import Path

import pytest
from fastapi import UploadFile
from starlette.datastructures import Headers

from app.platform.storage import LocalStorage, StorageObject


def _make_upload_file(
    filename: str, data: bytes, content_type: str = "text/plain"
) -> UploadFile:
    headers = Headers({"content-type": content_type})
    return UploadFile(filename=filename, file=BytesIO(data), headers=headers)


class TestLocalStorage:
    @pytest.mark.anyio
    async def test_upload_and_download(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalStorage(base_dir=tmpdir, base_url="/uploads")
            data = b"hello world"
            upload_file = _make_upload_file("test.txt", data)
            obj = await storage.upload(upload_file, filename="test.txt")
            assert obj.path == "test.txt"
            assert obj.size_bytes == len(data)
            assert obj.checksum is not None
            assert obj.url == "/uploads/test.txt"
            downloaded = await storage.download("test.txt")
            assert downloaded == data

    @pytest.mark.anyio
    async def test_delete(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalStorage(base_dir=tmpdir, base_url="/uploads")
            data = b"to be deleted"
            upload_file = _make_upload_file("del.txt", data)
            await storage.upload(upload_file, filename="del.txt")
            await storage.delete("del.txt")
            assert not (Path(tmpdir) / "del.txt").exists()

    @pytest.mark.anyio
    async def test_get_url(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalStorage(base_dir=tmpdir, base_url="/media")
            assert storage.get_url("file.png") == "/media/file.png"
            assert storage.get_url("/file.png") == "/media/file.png"

    @pytest.mark.anyio
    async def test_upload_generates_checksum(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalStorage(base_dir=tmpdir)
            data = b"checksum test"
            upload_file = _make_upload_file("chk.txt", data)
            obj = await storage.upload(upload_file)
            assert obj.checksum is not None
            assert len(obj.checksum) == 64  # SHA256 hex length

    @pytest.mark.anyio
    async def test_upload_without_filename_uses_uuid(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            storage = LocalStorage(base_dir=tmpdir)
            data = b"auto name"
            upload_file = _make_upload_file("original.txt", data)
            obj = await storage.upload(upload_file)
            assert obj.path.endswith("_original.txt")
            assert obj.size_bytes == len(data)
