"""API Key management engine for machine-to-machine authentication.

Usage::

    from app.platform.api_keys import ApiKeyEngine

    engine = ApiKeyEngine()
    prefix, raw_key = engine.generate_raw_key()
    key_hash = engine.hash_key(raw_key)
    # Persist prefix + hash in PlatformApiKey model.

    is_valid = engine.verify_key(raw_key, key_hash)
"""

from __future__ import annotations

import hashlib
import hmac
import secrets
import string
from typing import Any


class ApiKeyEngine:
    """Lightweight engine for API key lifecycle (generate, hash, verify)."""

    ALPHABET = string.ascii_lowercase + string.digits
    PREFIX_LEN = 8
    SECRET_LEN = 40
    HASH_ALGORITHM = "sha256"

    @classmethod
    def generate_raw_key(cls) -> tuple[str, str]:
        """Return ``(prefix, full_key)``.

        The *prefix* is used for fast DB lookups; the *full_key* is shown
        exactly once to the caller and must be stored hashed.
        """
        prefix = "".join(secrets.choice(cls.ALPHABET) for _ in range(cls.PREFIX_LEN))
        secret = "".join(secrets.choice(cls.ALPHABET) for _ in range(cls.SECRET_LEN))
        return prefix, f"{prefix}.{secret}"

    @classmethod
    def hash_key(cls, full_key: str) -> str:
        """Create a deterministic hash of *full_key* suitable for storage."""
        return hashlib.sha256(full_key.encode("utf-8")).hexdigest()

    @classmethod
    def verify_key(cls, full_key: str, key_hash: str) -> bool:
        """Compare *full_key* against the stored *key_hash*."""
        if not full_key or not key_hash:
            return False
        expected = cls.hash_key(full_key)
        return hmac.compare_digest(expected, key_hash)

    @classmethod
    def extract_from_header(cls, headers: dict[str, Any]) -> str | None:
        """Pull the ``X-API-Key`` value from a header mapping."""
        # Support both case-sensitive and lower-case key lookups.
        for key in ("X-API-Key", "x-api-key"):
            value = headers.get(key)
            if value:
                return str(value).strip()
        return None
