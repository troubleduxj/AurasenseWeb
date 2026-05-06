from __future__ import annotations

from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import require_permission
from app.schemas.system.notification import (
    NotificationChannelConfigCreate,
    NotificationChannelConfigRead,
    NotificationChannelConfigUpdate,
    NotificationChannelTestRequest,
    NotificationChannelTestResponse,
    NotificationDeliveryLogRead,
)
from app.services.system.notification_channels import (
    create_notification_channel_config,
    delete_notification_channel_config,
    list_notification_channel_configs,
    list_notification_delivery_logs,
    retry_notification_delivery,
    test_notification_channel,
    update_notification_channel_config,
)

router = APIRouter(prefix="/system/notification-channels", tags=["system-notification-channels"])


@router.get("", response_model=list[NotificationChannelConfigRead])
async def list_notification_channels_endpoint(
    keyword: str | None = None,
    enabled: bool | None = None,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:notification:view")),
) -> list[NotificationChannelConfigRead]:
    return await list_notification_channel_configs(session, keyword=keyword, enabled=enabled)


@router.post("", response_model=NotificationChannelConfigRead, status_code=status.HTTP_201_CREATED)
async def create_notification_channel_endpoint(
    payload: NotificationChannelConfigCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:notification:view")),
) -> NotificationChannelConfigRead:
    return await create_notification_channel_config(session, payload, actor=current_user)


@router.put("/{channel_id}", response_model=NotificationChannelConfigRead)
async def update_notification_channel_endpoint(
    channel_id: UUID,
    payload: NotificationChannelConfigUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:notification:view")),
) -> NotificationChannelConfigRead:
    return await update_notification_channel_config(session, channel_id, payload, actor=current_user)


@router.delete("/{channel_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_notification_channel_endpoint(
    channel_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:notification:view")),
) -> None:
    await delete_notification_channel_config(session, channel_id, actor=current_user)


@router.post("/{channel_id}/test", response_model=NotificationChannelTestResponse)
async def test_notification_channel_endpoint(
    channel_id: UUID,
    payload: NotificationChannelTestRequest,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:notification:view")),
) -> NotificationChannelTestResponse:
    return await test_notification_channel(session, channel_id, payload, actor=current_user)


@router.get("/delivery-logs", response_model=list[NotificationDeliveryLogRead])
async def list_notification_delivery_logs_endpoint(
    keyword: str | None = None,
    channel_type: str | None = None,
    status: str | None = None,
    limit: int = 50,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:notification:view")),
) -> list[NotificationDeliveryLogRead]:
    return await list_notification_delivery_logs(
        session,
        keyword=keyword,
        channel_type=channel_type,
        status=status,
        limit=limit,
    )


@router.post("/delivery-logs/{delivery_id}/retry", response_model=NotificationDeliveryLogRead)
async def retry_notification_delivery_endpoint(
    delivery_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:notification:view")),
) -> NotificationDeliveryLogRead:
    return await retry_notification_delivery(session, delivery_id, actor=current_user)
