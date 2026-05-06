from uuid import UUID

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import get_current_session, require_permission
from app.schemas.system.sessions import (
    SystemSessionBulkRevokeRequest,
    SystemSessionBulkRevokeResponse,
    SystemSessionListResponse,
    SystemSessionRead,
    SystemSessionRevokeRequest,
)
from app.services.system.sessions import (
    bulk_revoke_sessions,
    list_system_sessions,
    revoke_session,
)

router = APIRouter(prefix="/system/sessions", tags=["system-sessions"])


@router.get("", response_model=SystemSessionListResponse)
async def list_system_sessions_endpoint(
    status: str | None = None,
    user_id: UUID | None = None,
    session_id: UUID | None = None,
    keyword: str | None = None,
    current_only: bool = False,
    page: int = 1,
    page_size: int = 20,
    session: AsyncSession = Depends(get_db_session),
    current_session=Depends(get_current_session),
    current_user=Depends(require_permission("system:session:view")),
) -> SystemSessionListResponse:
    return await list_system_sessions(
        session,
        current_session_id=current_session.id,
        status=status,
        user_id=user_id,
        session_id=session_id,
        keyword=keyword,
        current_only=current_only,
        page=page,
        page_size=page_size,
    )


@router.post("/{session_id}/revoke", response_model=SystemSessionRead)
async def revoke_system_session_endpoint(
    session_id: UUID,
    payload: SystemSessionRevokeRequest,
    request: Request,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:session:update")),
) -> SystemSessionRead:
    return await revoke_session(
        session,
        session_id=session_id,
        actor=current_user,
        reason=payload.reason,
        ip_address=request.client.host if request.client else None,
    )


@router.post("/bulk-revoke", response_model=SystemSessionBulkRevokeResponse)
async def bulk_revoke_system_sessions_endpoint(
    payload: SystemSessionBulkRevokeRequest,
    request: Request,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:session:update")),
) -> SystemSessionBulkRevokeResponse:
    return await bulk_revoke_sessions(
        session,
        session_ids=payload.session_ids,
        actor=current_user,
        reason=payload.reason,
        ip_address=request.client.host if request.client else None,
    )
