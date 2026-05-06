from fastapi import APIRouter, Depends

from app.api.v1.auth import router as auth_router
from app.api.v1.health import router as health_router
from app.api.v1.system_access import router as system_access_router
from app.api.v1.system_api_keys import router as system_api_keys_router
from app.api.v1.system_audit_logs import router as system_audit_logs_router
from app.api.v1.system_configs import router as system_configs_router
from app.api.v1.system_dictionaries import router as system_dictionaries_router
from app.api.v1.system_departments import router as system_departments_router
from app.api.v1.system_import_batches import router as system_import_batches_router
from app.api.v1.system_menus import router as system_menus_router
from app.api.v1.system_notifications import router as system_notifications_router
from app.api.v1.system_notification_channels import router as system_notification_channels_router
from app.api.v1.system_plugins import router as system_plugins_router
from app.api.v1.system_roles import router as system_roles_router
from app.api.v1.system_scheduled_jobs import router as system_scheduled_jobs_router
from app.api.v1.system_sessions import router as system_sessions_router
from app.api.v1.system_tasks import router as system_tasks_router
from app.api.v1.system_users import router as system_users_router
from app.api.v1.system_workbench import router as system_workbench_router
from app.api.v1.system_workflows import router as system_workflows_router
from app.core.security import get_current_user

from app.api.v1.auto_crud import build_auto_crud_router


def build_v1_router() -> APIRouter:
    """Build the V1 API router.

    This factory is called *after* plugins have been discovered so that
    ``registry.mount_routes(v1_router)`` can happen before the router is
    included into the application.
    """
    router = APIRouter()
    router.include_router(health_router, tags=["health"])
    router.include_router(auth_router)
    router.include_router(system_configs_router)
    router.include_router(system_access_router)
    router.include_router(
        system_departments_router, dependencies=[Depends(get_current_user)]
    )
    router.include_router(
        system_dictionaries_router, dependencies=[Depends(get_current_user)]
    )
    router.include_router(system_users_router, dependencies=[Depends(get_current_user)])
    router.include_router(system_roles_router, dependencies=[Depends(get_current_user)])
    router.include_router(
        system_sessions_router, dependencies=[Depends(get_current_user)]
    )
    router.include_router(system_menus_router, dependencies=[Depends(get_current_user)])
    router.include_router(
        system_audit_logs_router, dependencies=[Depends(get_current_user)]
    )
    router.include_router(
        system_import_batches_router, dependencies=[Depends(get_current_user)]
    )
    router.include_router(
        system_plugins_router, dependencies=[Depends(get_current_user)]
    )
    router.include_router(
        system_scheduled_jobs_router, dependencies=[Depends(get_current_user)]
    )
    router.include_router(system_tasks_router, dependencies=[Depends(get_current_user)])
    router.include_router(
        system_api_keys_router, dependencies=[Depends(get_current_user)]
    )
    router.include_router(
        system_workflows_router, dependencies=[Depends(get_current_user)]
    )
    router.include_router(
        system_notifications_router, dependencies=[Depends(get_current_user)]
    )
    router.include_router(
        system_notification_channels_router, dependencies=[Depends(get_current_user)]
    )
    router.include_router(
        system_workbench_router, dependencies=[Depends(get_current_user)]
    )
    # Auto-CRUD endpoints generated from plugin AdminConfig registrations
    auto_crud = build_auto_crud_router()
    if auto_crud.routes:
        router.include_router(auto_crud, dependencies=[Depends(get_current_user)])
    return router
