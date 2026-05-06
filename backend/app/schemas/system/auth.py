from datetime import datetime
from uuid import UUID

from pydantic import Field

from app.schemas.base import SchemaBase


class LoginRequest(SchemaBase):
    username: str = Field(min_length=1, max_length=64)
    password: str = Field(min_length=1, max_length=128)


class CurrentUserRead(SchemaBase):
    id: UUID
    username: str
    display_name: str
    email: str | None
    is_active: bool
    is_superuser: bool
    last_login_at: datetime | None
    current_session_id: UUID | None = None


class LoginResponse(SchemaBase):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: CurrentUserRead


class LogoutResponse(SchemaBase):
    success: bool = True
    session_id: UUID | None = None


class SsoAuthorizationResponse(SchemaBase):
    authorization_url: str


class SsoCallbackResponse(SchemaBase):
    redirect_url: str
