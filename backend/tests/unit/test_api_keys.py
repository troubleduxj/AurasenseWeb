"""Unit tests for the API key engine."""

from __future__ import annotations

import pytest

from app.platform.api_keys import ApiKeyEngine


class TestApiKeyEngine:
    def test_generate_raw_key_format(self) -> None:
        prefix, full = ApiKeyEngine.generate_raw_key()
        assert "." in full
        assert full.startswith(prefix)
        assert len(prefix) == ApiKeyEngine.PREFIX_LEN
        assert len(full.split(".")[1]) == ApiKeyEngine.SECRET_LEN

    def test_generate_raw_key_unique(self) -> None:
        keys = {ApiKeyEngine.generate_raw_key()[1] for _ in range(100)}
        assert len(keys) == 100

    def test_hash_key_deterministic(self) -> None:
        h1 = ApiKeyEngine.hash_key("abc")
        h2 = ApiKeyEngine.hash_key("abc")
        assert h1 == h2
        assert len(h1) == 64

    def test_verify_key_success(self) -> None:
        full = "prefix.secretvalue123"
        h = ApiKeyEngine.hash_key(full)
        assert ApiKeyEngine.verify_key(full, h) is True

    def test_verify_key_failure(self) -> None:
        h = ApiKeyEngine.hash_key("real")
        assert ApiKeyEngine.verify_key("fake", h) is False

    def test_verify_key_empty(self) -> None:
        assert ApiKeyEngine.verify_key("", "hash") is False
        assert ApiKeyEngine.verify_key("key", "") is False

    def test_extract_from_header_x_api_key(self) -> None:
        assert ApiKeyEngine.extract_from_header({"X-API-Key": "my-key"}) == "my-key"

    def test_extract_from_header_lowercase(self) -> None:
        assert ApiKeyEngine.extract_from_header({"x-api-key": "low-key"}) == "low-key"

    def test_extract_from_header_missing(self) -> None:
        assert ApiKeyEngine.extract_from_header({"Authorization": "Bearer x"}) is None

    def test_extract_strips_whitespace(self) -> None:
        assert ApiKeyEngine.extract_from_header({"X-API-Key": "  key  "}) == "key"
