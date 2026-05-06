from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

from sqlalchemy import Select, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.system.session import SystemSession


async def add_session(session: AsyncSession, entity: SystemSession) -> SystemSession:
    session.add(entity)
    await session.flush()
    return entity


async def get_session_by_id(session: AsyncSession, session_id: UUID) -> SystemSession | None:
    return await session.get(SystemSession, session_id)


async def get_session_by_key(session: AsyncSession, session_key: str) -> SystemSession | None:
    statement = select(SystemSession).where(SystemSession.session_key == session_key).limit(1)
    return await session.scalar(statement)


async def list_sessions(
    session: AsyncSession,
    *,
    status: str | None = None,
    user_id: UUID | None = None,
    session_id: UUID | None = None,
    keyword: str | None = None,
    current_session_id: UUID | None = None,
    current_only: bool = False,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[SystemSession], int]:
    statement: Select[tuple[SystemSession]] = select(SystemSession)

    if status:
        statement = statement.where(SystemSession.status == status)
    if user_id:
        statement = statement.where(SystemSession.user_id == user_id)
    if session_id:
        statement = statement.where(SystemSession.id == session_id)
    if current_only and current_session_id:
        statement = statement.where(SystemSession.id == current_session_id)
    if keyword:
        pattern = f"%{keyword}%"
        statement = statement.where(
            or_(
                SystemSession.ip_address.ilike(pattern),
                SystemSession.user_agent.ilike(pattern),
                SystemSession.revoke_reason.ilike(pattern),
                SystemSession.session_key.ilike(pattern),
            ),
        )

    count_statement = select(func.count()).select_from(statement.subquery())
    total = int((await session.scalar(count_statement)) or 0)

    offset = max(0, (page - 1) * page_size)
    statement = statement.order_by(SystemSession.created_at.desc()).offset(offset).limit(page_size)
    return list((await session.scalars(statement)).all()), total


async def list_active_sessions_by_user(
    session: AsyncSession,
    *,
    user_id: UUID,
    limit: int = 200,
) -> list[SystemSession]:
    statement: Select[tuple[SystemSession]] = (
        select(SystemSession)
        .where(
            SystemSession.user_id == user_id,
            SystemSession.status == "active",
        )
        .order_by(SystemSession.created_at.asc())
        .limit(limit)
    )
    return list((await session.scalars(statement)).all())


async def count_active_sessions(session: AsyncSession) -> int:
    now = datetime.now(timezone.utc)
    statement = select(func.count()).select_from(SystemSession).where(
        SystemSession.status == "active",
        SystemSession.expires_at > now,
    )
    return int((await session.scalar(statement)) or 0)
