from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import require_permission
from app.schemas.system.operations import SystemAuditLogListResponse
from app.services.system.operations import list_system_audit_logs

router = APIRouter(prefix="/system/audit-logs", tags=["system-audit-logs"])


@router.get("", response_model=SystemAuditLogListResponse)
async def list_system_audit_logs_endpoint(
    module: str | None = None,
    action: str | None = None,
    status: str | None = None,
    actor: str | None = None,
    target_type: str | None = None,
    target_id: str | None = None,
    keyword: str | None = None,
    page: int = 1,
    page_size: int = 20,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:audit-log:view")),
) -> SystemAuditLogListResponse:
    return await list_system_audit_logs(
        session,
        module=module,
        action=action,
        status=status,
        actor=actor,
        target_type=target_type,
        target_id=target_id,
        keyword=keyword,
        page=page,
        page_size=page_size,
    )
