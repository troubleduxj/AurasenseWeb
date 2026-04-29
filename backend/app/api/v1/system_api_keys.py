"""API key management endpoints."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import get_current_user
from app.models.system.api_key import PlatformApiKey
from app.models.system.user import SystemUser
from app.platform.api_keys import ApiKeyEngine

router = APIRouter(prefix="/system/api-keys", tags=["api-keys"])


def _key_to_dict(key: PlatformApiKey) -> dict[str, Any]:
    return {
        "id": str(key.id),
        "name": key.name,
        "key_prefix": key.key_prefix,
        "scopes": key.scopes or [],
        "rate_limit": key.rate_limit,
        "expires_at": key.expires_at.isoformat() if key.expires_at else None,
        "last_used_at": key.last_used_at.isoformat() if key.last_used_at else None,
        "active": key.active,
        "created_at": key.created_at.isoformat(),
    }


@router.get("", response_model=list[dict[str, Any]])
async def list_api_keys(
    active: str | None = None,
    keyword: str | None = None,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> list[dict[str, Any]]:
    result = await session.execute(
        select(PlatformApiKey).order_by(PlatformApiKey.created_at.desc())
    )
    keys = result.scalars().all()
    items = [_key_to_dict(k) for k in keys]
    if active is not None:
        flag = active.lower() == "true"
        items = [i for i in items if i["active"] == flag]
    if keyword:
        kw = keyword.lower()
        items = [
            i for i in items if kw in i["name"].lower() or kw in i["key_prefix"].lower()
        ]
    return items


@router.post("", response_model=dict[str, Any], status_code=status.HTTP_201_CREATED)
async def create_api_key(
    payload: dict[str, Any],
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> dict[str, Any]:
    prefix, raw_key = ApiKeyEngine.generate_raw_key()
    key_hash = ApiKeyEngine.hash_key(raw_key)

    expires_at_str = payload.get("expires_at")
    expires_at = None
    if expires_at_str:
        try:
            expires_at = datetime.fromisoformat(expires_at_str)
            if expires_at.tzinfo is None:
                expires_at = expires_at.replace(tzinfo=timezone.utc)
        except ValueError:
            expires_at = datetime.strptime(str(expires_at_str), "%Y-%m-%d").replace(
                tzinfo=timezone.utc
            )

    scopes = payload.get("scopes") or []
    if isinstance(scopes, str):
        scopes = [s.strip() for s in scopes.split(",") if s.strip()]

    key = PlatformApiKey(
        name=payload["name"],
        key_hash=key_hash,
        key_prefix=prefix,
        owner_id=current_user.id,
        scopes=scopes,
        rate_limit=payload.get("rate_limit"),
        expires_at=expires_at,
    )
    session.add(key)
    await session.commit()
    return {**_key_to_dict(key), "raw_key": raw_key}


@router.post("/{key_id}/revoke", response_model=dict[str, Any])
async def revoke_api_key(
    key_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> dict[str, Any]:
    key = await session.get(PlatformApiKey, key_id)
    if key is None:
        raise ValueError("API key not found")
    key.active = False
    await session.commit()
    return _key_to_dict(key)


@router.delete("/{key_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_api_key(
    key_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> None:
    key = await session.get(PlatformApiKey, key_id)
    if key is None:
        return
    await session.delete(key)
    await session.commit()
