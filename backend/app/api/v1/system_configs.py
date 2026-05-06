from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import require_permission
from app.schemas.system.operations import (
    SystemConfigCreate,
    SystemConfigRead,
    SystemConfigUpdate,
)
from app.schemas.system.public import (
    PublicBrandingRead,
    PublicSsoProviderRead,
    PublicThemeRead,
)
from app.services.system.operations import (
    create_system_config,
    get_public_branding,
    get_public_sso_provider,
    get_public_theme,
    list_system_configs,
    update_system_config,
)

router = APIRouter(prefix="/system/configs", tags=["system-configs"])


@router.get("/public/branding", response_model=PublicBrandingRead)
async def get_public_branding_endpoint(
    session: AsyncSession = Depends(get_db_session),
) -> PublicBrandingRead:
    return await get_public_branding(session)


@router.get("/public/theme", response_model=PublicThemeRead)
async def get_public_theme_endpoint(
    session: AsyncSession = Depends(get_db_session),
) -> PublicThemeRead:
    return await get_public_theme(session)


@router.get("/public/sso", response_model=PublicSsoProviderRead)
async def get_public_sso_endpoint(
    session: AsyncSession = Depends(get_db_session),
) -> PublicSsoProviderRead:
    return await get_public_sso_provider(session)


@router.get("", response_model=list[SystemConfigRead])
async def list_system_configs_endpoint(
    category: str | None = None,
    enabled: bool | None = None,
    keyword: str | None = None,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:config:view")),
) -> list[SystemConfigRead]:
    return await list_system_configs(
        session, category=category, enabled=enabled, keyword=keyword
    )


@router.post("", response_model=SystemConfigRead, status_code=status.HTTP_201_CREATED)
async def create_system_config_endpoint(
    payload: SystemConfigCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:config:create")),
) -> SystemConfigRead:
    return await create_system_config(session, payload, actor=current_user)


@router.put("/{entry_id}", response_model=SystemConfigRead)
async def update_system_config_endpoint(
    entry_id: UUID,
    payload: SystemConfigUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:config:update")),
) -> SystemConfigRead:
    return await update_system_config(session, entry_id, payload, actor=current_user)
