from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.db import get_db_session
from app.core.security import require_permission
from app.schemas.system.operations import (
    AdminImportBatchEventRead,
    AdminImportBatchListResponse,
    AdminImportBatchMetricsRead,
    AdminImportBatchRead,
    AdminImportBatchRecoverResponse,
)
from app.services.system.operations import (
    build_admin_import_batch_report,
    cancel_admin_import_batch,
    cleanup_expired_admin_import_batch_files,
    download_admin_import_batch_source,
    get_admin_import_batch,
    get_admin_import_batch_metrics,
    list_admin_import_batch_events,
    list_admin_import_batches,
    recover_stale_admin_import_batches,
    retry_admin_import_batch,
)

router = APIRouter(prefix="/system/import-batches", tags=["system-import-batches"])


@router.get("", response_model=AdminImportBatchListResponse)
async def list_admin_import_batches_endpoint(
    resource: str | None = None,
    status: str | None = None,
    dry_run: bool | None = None,
    actor: str | None = None,
    keyword: str | None = None,
    page: int = 1,
    page_size: int = 20,
    session: AsyncSession = Depends(get_db_session),
    _current_user=Depends(require_permission("system:import-batch:view")),
) -> AdminImportBatchListResponse:
    return await list_admin_import_batches(
        session,
        resource=resource,
        status=status,
        dry_run=dry_run,
        actor=actor,
        keyword=keyword,
        page=page,
        page_size=page_size,
    )


@router.get("/metrics", response_model=AdminImportBatchMetricsRead)
async def get_admin_import_batch_metrics_endpoint(
    session: AsyncSession = Depends(get_db_session),
    _current_user=Depends(require_permission("system:import-batch:view")),
) -> AdminImportBatchMetricsRead:
    return await get_admin_import_batch_metrics(session)


@router.post("/recover-stale", response_model=AdminImportBatchRecoverResponse)
async def recover_stale_admin_import_batches_endpoint(
    session: AsyncSession = Depends(get_db_session),
    _current_user=Depends(require_permission("system:import-batch:cleanup")),
) -> AdminImportBatchRecoverResponse:
    return await recover_stale_admin_import_batches(session)


@router.post("/cleanup")
async def cleanup_admin_import_batch_files_endpoint(
    session: AsyncSession = Depends(get_db_session),
    _current_user=Depends(require_permission("system:import-batch:cleanup")),
) -> dict[str, int]:
    return {"removed": await cleanup_expired_admin_import_batch_files(session)}


@router.get("/{batch_id}", response_model=AdminImportBatchRead)
async def get_admin_import_batch_endpoint(
    batch_id: str,
    session: AsyncSession = Depends(get_db_session),
    _current_user=Depends(require_permission("system:import-batch:view")),
) -> AdminImportBatchRead:
    return await get_admin_import_batch(session, batch_id)


@router.get("/{batch_id}/events", response_model=list[AdminImportBatchEventRead])
async def list_admin_import_batch_events_endpoint(
    batch_id: str,
    session: AsyncSession = Depends(get_db_session),
    _current_user=Depends(require_permission("system:import-batch:view")),
) -> list[AdminImportBatchEventRead]:
    return await list_admin_import_batch_events(session, batch_id)


@router.get("/{batch_id}/report")
async def download_admin_import_batch_report_endpoint(
    batch_id: str,
    format: str = Query("json", pattern="^(json|csv)$"),
    session: AsyncSession = Depends(get_db_session),
    _current_user=Depends(require_permission("system:import-batch:download-report")),
) -> Response:
    content, media_type = await build_admin_import_batch_report(session, batch_id, format=format)
    filename = f"{batch_id}-import-report.{format}"
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/{batch_id}/source")
async def download_admin_import_batch_source_endpoint(
    batch_id: str,
    session: AsyncSession = Depends(get_db_session),
    _current_user=Depends(require_permission("system:import-batch:download-source")),
) -> Response:
    content, filename, media_type = await download_admin_import_batch_source(session, batch_id)
    return Response(
        content=content,
        media_type=media_type,
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.post("/{batch_id}/cancel", response_model=AdminImportBatchRead)
async def cancel_admin_import_batch_endpoint(
    batch_id: str,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:import-batch:cancel")),
) -> AdminImportBatchRead:
    return await cancel_admin_import_batch(session, batch_id, actor=current_user)


@router.post("/{batch_id}/retry", response_model=AdminImportBatchRead)
async def retry_admin_import_batch_endpoint(
    batch_id: str,
    session: AsyncSession = Depends(get_db_session),
    current_user=Depends(require_permission("system:import-batch:retry")),
) -> AdminImportBatchRead:
    return await retry_admin_import_batch(session, batch_id, actor=current_user)
