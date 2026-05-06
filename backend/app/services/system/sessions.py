from __future__ import annotations

import secrets
from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.session import SystemSession
from app.models.system.user import SystemUser
from app.repositories.system.auth import get_user_by_id
from app.repositories.system import operations as operations_repository
from app.repositories.system.sessions import add_session, get_session_by_id, list_active_sessions_by_user, list_sessions
from app.schemas.system.sessions import (
    SystemSessionBulkRevokeResponse,
    SystemSessionListResponse,
    SystemSessionRead,
    SystemSessionSummary,
)
from app.services.system.exceptions import SystemConflictError, SystemNotFoundError
from app.services.system.operations import record_audit_log


def build_session_token_claims(*, user_id: UUID, session_id: UUID, expires_in_seconds: int) -> tuple[str, dict[str, object]]:
    expires_at = datetime.now(timezone.utc) + timedelta(seconds=expires_in_seconds)
    token_jti = secrets.token_urlsafe(24)
    payload = {
        "sub": str(user_id),
        "sid": str(session_id),
        "jti": token_jti,
        "exp": int(expires_at.timestamp()),
        "token_type": "access",
    }
    return token_jti, payload


async def get_runtime_config_int(
    session: AsyncSession,
    *,
    key: str,
    default: int,
    minimum: int = 1,
) -> int:
    entry = await operations_repository.get_config_by_key(session, key)
    if entry is None or not entry.enabled:
        return default

    try:
        return max(minimum, int(float(entry.value.strip())))
    except (TypeError, ValueError):
        return default


async def create_user_session(
    session: AsyncSession,
    *,
    user: SystemUser,
    expires_in_seconds: int,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> SystemSession:
    max_active_sessions = await get_runtime_config_int(
        session,
        key="security.session_max_active_per_user",
        default=3,
        minimum=1,
    )
    active_sessions = await list_active_sessions_by_user(session, user_id=user.id, limit=500)
    if max_active_sessions > 0 and len(active_sessions) >= max_active_sessions:
        overflow = len(active_sessions) - max_active_sessions + 1
        for stale_session in active_sessions[:overflow]:
            await _mark_session_revoked(
                session,
                entity=stale_session,
                actor=user,
                reason="Exceeded max active sessions per user.",
                ip_address=ip_address,
                action="auto_revoke",
                message="Automatically revoked due to max active session policy.",
            )

    now = datetime.now(timezone.utc)
    entity = SystemSession(
        id=uuid4(),
        user_id=user.id,
        session_key=secrets.token_urlsafe(18),
        token_jti=secrets.token_urlsafe(24),
        status="active",
        ip_address=ip_address,
        user_agent=user_agent,
        last_seen_at=now,
        expires_at=now + timedelta(seconds=expires_in_seconds),
    )
    return await add_session(session, entity)


async def touch_session(
    session: AsyncSession,
    entity: SystemSession,
) -> None:
    entity.last_seen_at = datetime.now(timezone.utc)
    await session.flush()


async def get_valid_session(
    session: AsyncSession,
    *,
    session_id: UUID,
    token_jti: str,
) -> SystemSession | None:
    entity = await get_session_by_id(session, session_id)
    if entity is None:
        return None

    now = datetime.now(timezone.utc)
    if entity.token_jti != token_jti:
        return None
    if entity.status != "active":
        return None
    if entity.expires_at <= now:
        return None

    entity.last_seen_at = now
    await session.commit()
    await session.refresh(entity)
    return entity


async def close_session(
    session: AsyncSession,
    *,
    entity: SystemSession,
    actor: SystemUser | None = None,
    ip_address: str | None = None,
) -> SystemSession:
    now = datetime.now(timezone.utc)
    entity.status = "closed"
    entity.logged_out_at = now
    entity.last_seen_at = now
    await record_audit_log(
        session,
        actor=actor,
        module="auth",
        action="logout",
        status="success",
        target_type="session",
        target_id=str(entity.id),
        target_name=entity.session_key,
        ip_address=ip_address,
        message="User signed out successfully.",
        detail={"session_status": entity.status},
    )
    await session.commit()
    await session.refresh(entity)
    return entity


async def _mark_session_revoked(
    session: AsyncSession,
    *,
    entity: SystemSession,
    actor: SystemUser,
    reason: str | None = None,
    ip_address: str | None = None,
    action: str = "revoke",
    message: str = "Revoked active session.",
) -> None:
    now = datetime.now(timezone.utc)
    entity.status = "revoked"
    entity.revoked_at = now
    entity.last_seen_at = now
    entity.revoke_reason = reason.strip() if reason else None
    entity.revoked_by_user_id = actor.id

    await record_audit_log(
        session,
        actor=actor,
        module="system.session",
        action=action,
        target_type="session",
        target_id=str(entity.id),
        target_name=entity.session_key,
        ip_address=ip_address,
        message=message,
        detail={"reason": entity.revoke_reason, "session_user_id": str(entity.user_id)},
    )


async def revoke_session(
    session: AsyncSession,
    *,
    session_id: UUID,
    actor: SystemUser,
    reason: str | None = None,
    ip_address: str | None = None,
) -> SystemSessionRead:
    entity = await get_session_by_id(session, session_id)
    if entity is None:
        raise SystemNotFoundError("Session not found")
    if entity.status != "active":
        raise SystemConflictError("Only active sessions can be revoked")

    await _mark_session_revoked(
        session,
        entity=entity,
        actor=actor,
        reason=reason,
        ip_address=ip_address,
        message="Revoked active session.",
    )
    await session.commit()
    return await build_session_read(session, entity, current_session_id=None)


async def bulk_revoke_sessions(
    session: AsyncSession,
    *,
    session_ids: list[UUID],
    actor: SystemUser,
    reason: str | None = None,
    ip_address: str | None = None,
) -> SystemSessionBulkRevokeResponse:
    revoked_items: list[SystemSessionRead] = []
    skipped_ids: list[UUID] = []

    for session_id in session_ids:
        entity = await get_session_by_id(session, session_id)
        if entity is None or entity.status != "active":
            skipped_ids.append(session_id)
            continue

        await _mark_session_revoked(
            session,
            entity=entity,
            actor=actor,
            reason=reason,
            ip_address=ip_address,
            action="bulk_revoke",
            message="Revoked active session through bulk operation.",
        )
        revoked_items.append(await build_session_read(session, entity, current_session_id=None))

    if revoked_items:
        await record_audit_log(
            session,
            actor=actor,
            module="system.session",
            action="bulk_revoke_summary",
            target_type="session_batch",
            target_id=str(actor.id),
            target_name=actor.username,
            ip_address=ip_address,
            message="Completed bulk revoke operation for selected sessions.",
            detail={
                "revoked_count": len(revoked_items),
                "skipped_count": len(skipped_ids),
                "session_ids": [str(item.id) for item in revoked_items],
            },
        )

    await session.commit()
    return SystemSessionBulkRevokeResponse(
        revoked_count=len(revoked_items),
        skipped_count=len(skipped_ids),
        skipped_ids=skipped_ids,
        items=revoked_items,
    )


async def build_session_read(
    session: AsyncSession,
    entity: SystemSession,
    *,
    current_session_id: UUID | None,
) -> SystemSessionRead:
    user = await get_user_by_id(session, entity.user_id)
    if user is None:
        raise SystemNotFoundError("Session user not found")

    now = datetime.now(timezone.utc)
    return SystemSessionRead(
        id=entity.id,
        user_id=entity.user_id,
        username=user.username,
        display_name=user.display_name,
        session_key=entity.session_key,
        token_jti=entity.token_jti,
        status=entity.status,
        ip_address=entity.ip_address,
        user_agent=entity.user_agent,
        is_current=entity.id == current_session_id,
        is_expired=entity.expires_at <= now,
        created_at=entity.created_at,
        last_seen_at=entity.last_seen_at,
        expires_at=entity.expires_at,
        logged_out_at=entity.logged_out_at,
        revoked_at=entity.revoked_at,
        revoke_reason=entity.revoke_reason,
    )


async def list_system_sessions(
    session: AsyncSession,
    *,
    current_session_id: UUID | None = None,
    status: str | None = None,
    user_id: UUID | None = None,
    session_id: UUID | None = None,
    keyword: str | None = None,
    current_only: bool = False,
    page: int = 1,
    page_size: int = 20,
) -> SystemSessionListResponse:
    normalized_page = max(1, page)
    normalized_page_size = max(1, min(page_size, 100))

    rows, total = await list_sessions(
        session,
        status=status,
        user_id=user_id,
        session_id=session_id,
        keyword=keyword,
        current_session_id=current_session_id,
        current_only=current_only,
        page=normalized_page,
        page_size=normalized_page_size,
    )
    items = [
        await build_session_read(session, row, current_session_id=current_session_id)
        for row in rows
    ]
    summary = SystemSessionSummary(
        total=len(items),
        active=sum(1 for item in items if item.status == "active" and not item.is_expired),
        revoked=sum(1 for item in items if item.status == "revoked"),
        closed=sum(1 for item in items if item.status == "closed"),
        expired=sum(1 for item in items if item.is_expired),
    )
    return SystemSessionListResponse(
        items=items,
        total=total,
        page=normalized_page,
        page_size=normalized_page_size,
        summary=summary,
    )
