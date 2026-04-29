"""System schemas."""

from app.schemas.system.access import CurrentUserAccessRead, SystemMenuNodeRead, SystemRoleSummaryRead
from app.schemas.system.auth import CurrentUserRead, LoginRequest, LoginResponse, LogoutResponse
from app.schemas.system.dictionary import (
    SystemDictDataCreate,
    SystemDictDataRead,
    SystemDictDataUpdate,
    SystemDictTypeCreate,
    SystemDictTypeRead,
    SystemDictTypeUpdate,
)
from app.schemas.system.management import (
    SystemMenuCreate,
    SystemMenuRead,
    SystemMenuUpdate,
    SystemRoleCreate,
    SystemRoleOptionRead,
    SystemRoleRead,
    SystemRoleUpdate,
    SystemUserCreate,
    SystemUserRead,
    SystemUserRoleAssignment,
    SystemUserUpdate,
)

__all__ = [
    "CurrentUserAccessRead",
    "CurrentUserRead",
    "LoginRequest",
    "LoginResponse",
    "LogoutResponse",
    "SystemDictDataCreate",
    "SystemDictDataRead",
    "SystemDictDataUpdate",
    "SystemDictTypeCreate",
    "SystemDictTypeRead",
    "SystemDictTypeUpdate",
    "SystemMenuCreate",
    "SystemMenuNodeRead",
    "SystemMenuRead",
    "SystemMenuUpdate",
    "SystemRoleCreate",
    "SystemRoleOptionRead",
    "SystemRoleRead",
    "SystemRoleSummaryRead",
    "SystemRoleUpdate",
    "SystemUserCreate",
    "SystemUserRead",
    "SystemUserRoleAssignment",
    "SystemUserUpdate",
]
