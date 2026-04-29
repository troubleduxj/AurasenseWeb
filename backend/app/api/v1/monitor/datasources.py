from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.exceptions import NotFoundError
from app.core.security import require_permission
from app.schemas.monitor.datasource import (
    DatasourceCreate,
    DatasourceRead,
    DatasourceUpdate,
)
from app.services.monitor.catalog import get_datasource, list_datasources
from app.services.monitor.management import (
    create_datasource,
    rollback_on_integrity_error,
    update_datasource,
)

router = APIRouter(prefix="/datasources", tags=["datasources"])


@router.get("", response_model=list[DatasourceRead])
async def list_datasources_endpoint(
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:datasource:view")),
) -> list[DatasourceRead]:
    return await list_datasources(session)


@router.get("/{datasource_id}", response_model=DatasourceRead)
async def get_datasource_endpoint(
    datasource_id: UUID,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:datasource:view")),
) -> DatasourceRead:
    datasource = await get_datasource(session, datasource_id)
    if datasource is None:
        raise NotFoundError("Datasource not found")
    return datasource


@router.post("", response_model=DatasourceRead, status_code=status.HTTP_201_CREATED)
async def create_datasource_endpoint(
    payload: DatasourceCreate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:datasource:create")),
) -> DatasourceRead:
    try:
        return await create_datasource(session, payload)
    except IntegrityError as error:
        await rollback_on_integrity_error(session, error)
        raise


@router.put("/{datasource_id}", response_model=DatasourceRead)
async def update_datasource_endpoint(
    datasource_id: UUID,
    payload: DatasourceUpdate,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("monitor:datasource:update")),
) -> DatasourceRead:
    return await update_datasource(session, datasource_id, payload)
