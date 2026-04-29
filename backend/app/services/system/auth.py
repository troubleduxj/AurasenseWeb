from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import create_access_token, verify_password
from app.models.system.user import SystemUser
from app.repositories.system.auth import get_user_by_username
from app.schemas.system.auth import CurrentUserRead, LoginResponse
from app.services.system.operations import record_audit_log
from app.services.system.sessions import build_session_token_claims, create_user_session, get_runtime_config_int


async def authenticate_user(
    session: AsyncSession,
    username: str,
    password: str,
    *,
    ip_address: str | None = None,
    user_agent: str | None = None,
) -> LoginResponse | None:
    user = await get_user_by_username(session, username)
    if user is None or not user.is_active:
        await record_audit_log(
            session,
            actor_username=username,
            module="auth",
            action="login",
            status="failed",
            target_type="session",
            target_name=username,
            ip_address=ip_address,
            message="Login failed due to invalid username or inactive account.",
            detail={"reason": "invalid_username_or_inactive"},
        )
        await session.commit()
        return None

    if not verify_password(password, user.password_hash):
        await record_audit_log(
            session,
            actor=user,
            module="auth",
            action="login",
            status="failed",
            target_type="session",
            target_id=str(user.id),
            target_name=user.username,
            ip_address=ip_address,
            message="Login failed due to invalid password.",
            detail={"reason": "invalid_password"},
        )
        await session.commit()
        return None

    user.last_login_at = datetime.now(timezone.utc)
    timeout_hours = await get_runtime_config_int(
        session,
        key="security.session_timeout_hours",
        default=max(1, settings.auth_access_token_expire_minutes // 60),
        minimum=1,
    )
    expires_in = timeout_hours * 60 * 60
    active_session = await create_user_session(
        session,
        user=user,
        expires_in_seconds=expires_in,
        ip_address=ip_address,
        user_agent=user_agent,
    )
    token_jti, token_payload = build_session_token_claims(
        user_id=user.id,
        session_id=active_session.id,
        expires_in_seconds=expires_in,
    )
    active_session.token_jti = token_jti
    await record_audit_log(
        session,
        actor=user,
        module="auth",
        action="login",
        status="success",
        target_type="session",
        target_id=str(active_session.id),
        target_name=active_session.session_key,
        ip_address=ip_address,
        message="User signed in successfully.",
        detail={
            "last_login_at": user.last_login_at.isoformat(),
            "session_key": active_session.session_key,
            "user_agent": user_agent,
        },
    )
    await session.commit()
    await session.refresh(user)

    token, expires_in = create_access_token(token_payload)
    return LoginResponse(
        access_token=token,
        expires_in=expires_in,
        user=CurrentUserRead.model_validate(user).model_copy(
            update={"current_session_id": active_session.id},
        ),
    )


def build_current_user_read(user: SystemUser, *, current_session_id=None) -> CurrentUserRead:
    return CurrentUserRead.model_validate(user).model_copy(
        update={"current_session_id": current_session_id},
    )
