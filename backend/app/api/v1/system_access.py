from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import get_current_user
from app.schemas.system.access import CurrentUserAccessRead
from app.services.system.access import build_current_user_access

router = APIRouter(prefix="/system/access", tags=["system-access"])


@router.get("", response_model=CurrentUserAccessRead)
async def current_user_access_endpoint(
    user=Depends(get_current_user),
    session: AsyncSession = Depends(get_db_session),
) -> CurrentUserAccessRead:
    return await build_current_user_access(session, user)
