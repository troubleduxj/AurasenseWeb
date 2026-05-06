from urllib.parse import urlencode

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.db import get_db_session
from app.core.exceptions import BadRequestError, UnauthorizedError
from app.core.security import get_current_session, get_current_user
from app.schemas.system.auth import (
    CurrentUserRead,
    LoginRequest,
    LoginResponse,
    LogoutResponse,
    SsoAuthorizationResponse,
)
from app.services.system.auth import (
    authenticate_sso_code,
    authenticate_user,
    build_current_user_read,
    build_sso_authorization,
)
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


@router.get("/sso/authorize", response_model=SsoAuthorizationResponse)
async def authorize_sso_endpoint(
    redirect: str | None = Query(default=None),
    session: AsyncSession = Depends(get_db_session),
) -> SsoAuthorizationResponse:
    return await build_sso_authorization(session, redirect_path=redirect)


@router.get("/sso/start")
async def start_sso_endpoint(
    redirect: str | None = Query(default=None),
    session: AsyncSession = Depends(get_db_session),
) -> RedirectResponse:
    authorization = await build_sso_authorization(session, redirect_path=redirect)
    return RedirectResponse(url=authorization.authorization_url, status_code=302)


@router.get("/sso/callback")
async def sso_callback_endpoint(
    request: Request,
    code: str | None = Query(default=None),
    state: str | None = Query(default=None),
    error: str | None = Query(default=None),
    session: AsyncSession = Depends(get_db_session),
) -> RedirectResponse:
    callback_path = settings.sso_frontend_callback_path
    if error:
        query = urlencode({"error": error})
        return RedirectResponse(url=f"{callback_path}?{query}", status_code=302)

    if not code or not state:
        raise BadRequestError("Missing SSO callback parameters")

    try:
        result, redirect_path = await authenticate_sso_code(
            session,
            code=code,
            state=state,
            ip_address=request.client.host if request.client else None,
            user_agent=request.headers.get("user-agent"),
        )
        query = urlencode(
            {
                "access_token": result.access_token,
                "expires_in": str(result.expires_in),
                "redirect": redirect_path,
            }
        )
    except UnauthorizedError as error_response:
        query = urlencode({"error": error_response.message})

    return RedirectResponse(url=f"{callback_path}?{query}", status_code=302)
