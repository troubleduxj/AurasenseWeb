from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.exceptions import UnauthorizedError
from app.core.security import get_current_session, get_current_user
from app.schemas.system.auth import (
    CurrentUserRead,
    LoginRequest,
    LoginResponse,
    LogoutResponse,
)
from app.services.system.auth import authenticate_user, build_current_user_read
from app.services.system.sessions import close_session

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=LoginResponse)
async def login_endpoint(
    payload: LoginRequest,
    request: Request,
    session: AsyncSession = Depends(get_db_session),
) -> LoginResponse:
    result = await authenticate_user(
        session,
        payload.username,
        payload.password,
        ip_address=request.client.host if request.client else None,
        user_agent=request.headers.get("user-agent"),
    )
    if result is None:
        raise UnauthorizedError("Invalid username or password")
    return result


@router.get("/me", response_model=CurrentUserRead)
async def current_user_endpoint(
    user=Depends(get_current_user),
    current_session=Depends(get_current_session),
) -> CurrentUserRead:
    return build_current_user_read(user, current_session_id=current_session.id)


@router.post("/logout", response_model=LogoutResponse)
async def logout_endpoint(
    request: Request,
    user=Depends(get_current_user),
    current_session=Depends(get_current_session),
    session: AsyncSession = Depends(get_db_session),
) -> LogoutResponse:
    closed_session = await close_session(
        session,
        entity=current_session,
        actor=user,
        ip_address=request.client.host if request.client else None,
    )
    return LogoutResponse(
        success=closed_session.status == "closed", session_id=closed_session.id
    )
