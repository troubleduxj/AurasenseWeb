from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.base import SchemaBase


class SystemSessionRead(SchemaBase):
    id: UUID
    user_id: UUID
    username: str = Field(min_length=1)
    display_name: str = Field(min_length=1)
    session_key: str
    token_jti: str
    status: str
    ip_address: str | None = None
    user_agent: str | None = None
    is_current: bool = False
    is_expired: bool = False
    created_at: datetime
    last_seen_at: datetime
    expires_at: datetime
    logged_out_at: datetime | None = None
    revoked_at: datetime | None = None
    revoke_reason: str | None = None


class SystemSessionSummary(SchemaBase):
    total: int
    active: int
    revoked: int
    closed: int
    expired: int


class SystemSessionListResponse(SchemaBase):
    items: list[SystemSessionRead]
    total: int
    page: int
    page_size: int
    summary: SystemSessionSummary


class SystemSessionRevokeRequest(SchemaBase):
    reason: str | None = Field(default=None, max_length=500)


class SystemSessionBulkRevokeRequest(SchemaBase):
    session_ids: list[UUID] = Field(min_length=1, max_length=100)
    reason: str | None = Field(default=None, max_length=500)


class SystemSessionBulkRevokeResponse(SchemaBase):
    revoked_count: int
    skipped_count: int
    skipped_ids: list[UUID] = Field(default_factory=list)
    items: list[SystemSessionRead] = Field(default_factory=list)
