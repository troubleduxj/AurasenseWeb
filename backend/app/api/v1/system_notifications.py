"""Notification management endpoints.

Provides read/unread/mark-read/delete operations for in-app notifications.
"""

from __future__ import annotations

from uuid import UUID

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import func, select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import get_current_user
from app.models.system.notification import PlatformNotification
from app.models.system.user import SystemUser
from app.schemas.system.notification import NotificationRead, NotificationUnreadCount

router = APIRouter(prefix="/system/notifications", tags=["system-notifications"])


@router.get("", response_model=list[NotificationRead])
async def list_notifications(
    unread_only: bool = False,
    handled_state: str | None = None,
    limit: int = 50,
    offset: int = 0,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> list[NotificationRead]:
    stmt = (
        select(PlatformNotification)
        .where(
            PlatformNotification.recipient_identifier == str(current_user.id),
        )
        .order_by(PlatformNotification.created_at.desc())
        .limit(limit)
        .offset(offset)
    )
    if unread_only:
        stmt = stmt.where(PlatformNotification.is_read.is_(False))
    if handled_state:
        stmt = stmt.where(PlatformNotification.handled_state == handled_state)
    result = await session.execute(stmt)
    items = result.scalars().all()
    return [NotificationRead.model_validate(i) for i in items]


@router.get("/unread-count", response_model=NotificationUnreadCount)
async def get_unread_count(
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> NotificationUnreadCount:
    result = await session.execute(
        select(func.count())
        .select_from(PlatformNotification)
        .where(
            PlatformNotification.recipient_identifier == str(current_user.id),
            PlatformNotification.is_read.is_(False),
        )
    )
    count = result.scalar_one() or 0
    return NotificationUnreadCount(count=count)


@router.post("/{notification_id}/mark-read", response_model=NotificationRead)
async def mark_notification_read(
    notification_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> NotificationRead:
    item = await session.get(PlatformNotification, notification_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Notification not found")
    if item.recipient_identifier != str(current_user.id):
        raise HTTPException(status_code=403, detail="Not your notification")

    item.is_read = True
    item.read_at = datetime.now(timezone.utc)
    await session.commit()
    await session.refresh(item)
    return NotificationRead.model_validate(item)


@router.post("/mark-all-read", status_code=status.HTTP_204_NO_CONTENT)
async def mark_all_notifications_read(
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> None:
    await session.execute(
        update(PlatformNotification)
        .where(
            PlatformNotification.recipient_identifier == str(current_user.id),
            PlatformNotification.is_read.is_(False),
        )
        .values(is_read=True)
    )
    await session.commit()


@router.post("/{notification_id}/mark-handled", response_model=NotificationRead)
async def mark_notification_handled(
    notification_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> NotificationRead:
    item = await session.get(PlatformNotification, notification_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Notification not found")
    if item.recipient_identifier != str(current_user.id):
        raise HTTPException(status_code=403, detail="Not your notification")

    item.handled_state = "handled"
    item.handled_at = datetime.now(timezone.utc)
    if not item.is_read:
        item.is_read = True
        item.read_at = item.handled_at

    await session.commit()
    await session.refresh(item)
    return NotificationRead.model_validate(item)


@router.delete("/{notification_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification(
    notification_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user: SystemUser = Depends(get_current_user),
) -> None:
    item = await session.get(PlatformNotification, notification_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Notification not found")
    if item.recipient_identifier != str(current_user.id):
        raise HTTPException(status_code=403, detail="Not your notification")
    await session.delete(item)
    await session.commit()
