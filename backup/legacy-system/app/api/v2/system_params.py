"""
系统参数管理 v2接口
提供系统参数管理的RESTful接口
"""

from typing import List, Optional
from fastapi import APIRouter, Request, Query, Body, Path
from tortoise.expressions import Q
from tortoise.transactions import in_transaction
from tortoise.exceptions import DoesNotExist, IntegrityError

from app.models.system import TSysConfig as SystemParam
from app.log import logger
from app.models.admin import User
from app.schemas.system import SysConfigCreate, SysConfigBatchDelete
from app.core.dependency import DependAuthPermission
from app.core.response_formatter_v2 import ResponseFormatterV2, APIv2ErrorDetail
from app.core.pagination import create_pagination_response
from app.controllers.system import config_controller

router = APIRouter()


@router.get("", summary="获取系统参数列表")
async def get_system_params(
    request: Request,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    param_name: Optional[str] = Query(None, description="参数名称"),
    param_key: Optional[str] = Query(None, description="参数键"),
    param_type: Optional[str] = Query(None, description="参数类型"),
    is_system: Optional[bool] = Query(None, description="是否系统内置"),
    is_active: Optional[bool] = Query(None, description="是否启用"),
    current_user: User = DependAuthPermission,
):
    formatter = ResponseFormatterV2(request)
    try:
        query = SystemParam.all()
        query_params = {}

        if search:
            query = query.filter(
                Q(param_name__icontains=search) | Q(param_key__icontains=search) | Q(description__icontains=search)
            )
            query_params["search"] = search
        if param_name:
            query = query.filter(param_name__icontains=param_name)
            query_params["param_name"] = param_name
        if param_key:
            query = query.filter(param_key__icontains=param_key)
            query_params["param_key"] = param_key
        if param_type:
            query = query.filter(param_type=param_type)
            query_params["param_type"] = param_type
        if is_system is not None:
            query = query.filter(is_system=is_system)
            query_params["is_system"] = is_system
        if is_active is not None:
            query = query.filter(is_active=is_active)
            query_params["is_active"] = is_active

        total = await query.count()
        offset = (page - 1) * page_size
        system_params = await query.offset(offset).limit(page_size).order_by("-created_at")

        data = [
            {
                "id": sp.id,
                "param_name": sp.param_name,
                "param_key": sp.param_key,
                "param_value": sp.param_value,
                "param_type": sp.param_type,
                "description": sp.description,
                "is_editable": sp.is_editable,
                "is_system": sp.is_system,
                "is_active": sp.is_active,
                "created_at": sp.created_at.isoformat() if sp.created_at else None,
                "updated_at": sp.updated_at.isoformat() if sp.updated_at else None,
            }
            for sp in system_params
        ]

        paginated_response = create_pagination_response(data=data, total=total, page=page, page_size=page_size)
        return formatter.success(data=paginated_response, message="获取系统参数列表成功", resource_type="system_params")
    except Exception as e:
        logger.error(f"获取系统参数列表失败: {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="获取系统参数列表时发生系统错误")


@router.get("/{param_id:int}", summary="获取系统参数详情")
async def get_system_param(
    request: Request, param_id: int = Path(..., description="参数ID"), current_user: User = DependAuthPermission
):
    formatter = ResponseFormatterV2(request)
    try:
        system_param = await SystemParam.get_or_none(id=param_id)
        if not system_param:
            return formatter.not_found(message="系统参数不存在")
        param_data = {
            "id": system_param.id,
            "param_name": system_param.param_name,
            "param_key": system_param.param_key,
            "param_value": system_param.param_value,
            "param_type": system_param.param_type,
            "description": system_param.description,
            "is_editable": system_param.is_editable,
            "is_system": system_param.is_system,
            "is_active": system_param.is_active,
            "created_at": system_param.created_at.isoformat() if system_param.created_at else None,
            "updated_at": system_param.updated_at.isoformat() if system_param.updated_at else None,
        }
        return formatter.success(
            data=param_data, message="获取系统参数详情成功", resource_id=str(param_id), resource_type="system_params"
        )
    except DoesNotExist:
        logger.warning(f"获取系统参数详情失败: 系统参数不存在 (ID: {param_id})")
        return formatter.not_found(message="系统参数不存在")
    except Exception as e:
        logger.error(f"获取系统参数详情失败: {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="获取系统参数详情时发生系统错误")


@router.post("", summary="创建系统参数")
async def create_system_param(
    request: Request, config_data: SysConfigCreate, current_user: User = DependAuthPermission
):
    formatter = ResponseFormatterV2(request)
    try:
        async with in_transaction("default"):
            existing_param = await SystemParam.get_or_none(param_key=config_data.param_key)
            if existing_param:
                return formatter.validation_error(
                    message="参数键已存在",
                    details=[
                        APIv2ErrorDetail(
                            field="param_key", code="DUPLICATE_KEY", message="参数键已存在", value=config_data.param_key
                        )
                    ],
                )

            new_param = SystemParam(
                param_name=config_data.param_name,
                param_key=config_data.param_key,
                param_value=config_data.param_value,
                param_type=config_data.param_type,
                description=config_data.description,
                is_editable=config_data.is_editable,
                is_system=config_data.is_system,
                is_active=config_data.is_active,
            )
            await new_param.save()

            return formatter.success(
                data={
                    "id": new_param.id,
                    "param_name": new_param.param_name,
                    "param_key": new_param.param_key,
                    "param_value": new_param.param_value,
                    "param_type": new_param.param_type,
                    "description": new_param.description,
                    "is_editable": new_param.is_editable,
                    "is_system": new_param.is_system,
                    "is_active": new_param.is_active,
                    "created_at": new_param.created_at.isoformat() if new_param.created_at else None,
                    "updated_at": new_param.updated_at.isoformat() if new_param.updated_at else None,
                },
                message="系统参数创建成功",
                code=201,
                resource_id=str(new_param.id),
                resource_type="system_params",
            )
    except IntegrityError as e:
        logger.warning(f"创建系统参数失败: 数据完整性错误 - {str(e)}")
        return formatter.bad_request(message=f"创建系统参数失败: {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"创建系统参数失败: 输入验证错误 - {str(e)}")
        return formatter.bad_request(message=f"创建系统参数失败: {str(e)}")
    except Exception as e:
        logger.error(f"创建系统参数失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="创建系统参数时发生系统错误")


@router.put("/{param_id:int}", summary="更新系统参数")
async def update_system_param(
    request: Request,
    param_id: int,
    param_name: Optional[str] = Body(None, description="参数名称"),
    param_key: Optional[str] = Body(None, description="参数键"),
    param_value: Optional[str] = Body(None, description="参数值"),
    param_type: Optional[str] = Body(None, description="参数类型"),
    description: Optional[str] = Body(None, description="描述"),
    is_editable: Optional[bool] = Body(None, description="是否允许前端编辑"),
    is_system: Optional[bool] = Body(None, description="是否系统内置"),
    is_active: Optional[bool] = Body(None, description="是否启用"),
    current_user: User = DependAuthPermission,
):
    formatter = ResponseFormatterV2(request)
    try:
        async with in_transaction("default"):
            system_param = await SystemParam.get_or_none(id=param_id)
            if not system_param:
                return formatter.not_found(message="系统参数不存在")

            if param_key and param_key != system_param.param_key:
                existing_param = await SystemParam.get_or_none(param_key=param_key)
                if existing_param and existing_param.id != param_id:
                    return formatter.validation_error(
                        message="参数键已存在",
                        details=[
                            APIv2ErrorDetail(
                                field="param_key", code="DUPLICATE_KEY", message="参数键已存在", value=param_key
                            )
                        ],
                    )

            update_data = {}
            if param_name is not None:
                update_data["param_name"] = param_name
            if param_key is not None:
                update_data["param_key"] = param_key
            if param_value is not None:
                update_data["param_value"] = param_value
            if param_type is not None:
                update_data["param_type"] = param_type
            if description is not None:
                update_data["description"] = description
            if is_editable is not None:
                update_data["is_editable"] = is_editable
            if is_system is not None:
                update_data["is_system"] = is_system
            if is_active is not None:
                update_data["is_active"] = is_active

            if update_data:
                await system_param.update_from_dict(update_data)
                await system_param.save()

            return formatter.success(
                data={
                    "id": system_param.id,
                    "param_name": system_param.param_name,
                    "param_key": system_param.param_key,
                    "param_value": system_param.param_value,
                    "param_type": system_param.param_type,
                    "description": system_param.description,
                    "is_editable": system_param.is_editable,
                    "is_system": system_param.is_system,
                    "is_active": system_param.is_active,
                    "created_at": system_param.created_at.isoformat() if system_param.created_at else None,
                    "updated_at": system_param.updated_at.isoformat() if system_param.updated_at else None,
                },
                message="系统参数更新成功",
                resource_id=str(param_id),
                resource_type="system_params",
            )
    except DoesNotExist:
        logger.warning(f"更新系统参数失败: 系统参数不存在 (ID: {param_id})")
        return formatter.not_found(message="系统参数不存在")
    except IntegrityError as e:
        logger.warning(f"更新系统参数失败: 数据完整性错误 - {str(e)}")
        return formatter.bad_request(message=f"更新系统参数失败: {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"更新系统参数失败: 输入验证错误 - {str(e)}")
        return formatter.bad_request(message=f"更新系统参数失败: {str(e)}")
    except Exception as e:
        logger.error(f"更新系统参数失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="更新系统参数时发生系统错误")


@router.delete("/{param_id:int}", summary="删除系统参数", dependencies=[DependAuthPermission])
async def delete_system_param(
    request: Request, param_id: int = Path(..., description="参数ID"), current_user: User = DependAuthPermission
):
    formatter = ResponseFormatterV2(request)
    try:
        async with in_transaction("default"):
            system_param = await SystemParam.get_or_none(id=param_id)
            if not system_param:
                return formatter.not_found(message="系统参数不存在")
            if system_param.is_system:
                return formatter.validation_error(
                    message="系统内置参数不允许删除",
                    details=[
                        APIv2ErrorDetail(
                            field="is_system", code="SYSTEM_PARAM", message="系统内置参数不允许删除", value=True
                        )
                    ],
                )
            await system_param.delete()
            return formatter.success(message="系统参数删除成功", code=204)
    except IntegrityError as e:
        logger.warning(f"删除系统参数失败: 数据完整性错误 - {str(e)}")
        return formatter.bad_request(message=f"删除系统参数失败: {str(e)}")
    except Exception as e:
        logger.error(f"删除系统参数失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="删除系统参数时发生系统错误")


@router.delete("/batch", summary="批量删除系统参数", dependencies=[DependAuthPermission])
async def batch_delete_system_params(
    request: Request, batch_data: SysConfigBatchDelete, current_user: User = DependAuthPermission
):
    formatter = ResponseFormatterV2(request)
    try:
        param_ids = batch_data.ids
        if len(param_ids) > 100:
            return formatter.validation_error(
                message="批量删除请求验证失败",
                details=[
                    APIv2ErrorDetail(
                        field="ids", code="EXCEED_MAX_LIMIT", message="批量删除数量不能超过100个", value=len(param_ids)
                    )
                ],
            )

        async with in_transaction("default"):
            deleted_count = 0
            failed_items = []
            skipped_items = []
            param_ids_to_check = list(set(param_ids))
            existing_params = await SystemParam.filter(id__in=param_ids_to_check)
            existing_param_dict = {param.id: param for param in existing_params}

            for param_id in param_ids_to_check:
                try:
                    if param_id not in existing_param_dict:
                        failed_items.append({"id": param_id, "reason": "系统参数不存在"})
                        continue
                    param = existing_param_dict[param_id]
                    if param.is_system:
                        skipped_items.append({"id": param_id, "reason": "系统内置参数不允许删除"})
                        continue
                    critical_param_keys = [
                        "system.version",
                        "system.name",
                        "system.logo",
                        "auth.jwt_secret",
                        "auth.token_expire",
                        "database.host",
                        "database.port",
                        "redis.host",
                    ]
                    if param.param_key in critical_param_keys:
                        skipped_items.append({"id": param_id, "reason": "关键系统参数，不允许删除"})
                        continue
                    await param.delete()
                    deleted_count += 1
                except IntegrityError as e:
                    failed_items.append({"id": param_id, "reason": f"删除失败: {str(e)}"})
                except Exception as e:
                    failed_items.append({"id": param_id, "reason": f"删除失败: {str(e)}"})

            response_data = {
                "deleted_count": deleted_count,
                "failed_items": failed_items,
                "skipped_items": skipped_items,
            }
            total_requested = len(param_ids_to_check)
            failed_count = len(failed_items)
            skipped_count = len(skipped_items)
            if deleted_count == total_requested:
                return formatter.success(
                    data=response_data,
                    message=f"批量删除操作完成，成功删除 {deleted_count} 个系统参数",
                    resource_type="system_params",
                )
            if deleted_count > 0:
                return formatter.partial_success(
                    data=response_data,
                    message=f"批量删除操作完成，成功: {deleted_count}，失败: {failed_count}，跳过: {skipped_count}",
                    code=207,
                    success_count=deleted_count,
                    failure_count=failed_count + skipped_count,
                    resource_type="system_params",
                )
            return formatter.bad_request(
                message="批量删除操作失败，没有系统参数被删除",
                details=[
                    APIv2ErrorDetail(
                        field="batch_operation",
                        code="BATCH_DELETE_FAILED",
                        message=f"所有 {total_requested} 个系统参数都无法删除",
                        value={"failed": failed_count, "skipped": skipped_count},
                    )
                ],
            )
    except Exception as e:
        logger.error(f"批量删除系统参数失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="批量删除系统参数时发生系统错误")


@router.get("/cached/{param_key}", summary="从缓存获取系统配置")
async def get_cached_config_value(request: Request, param_key: str = Path(..., description="参数键")):
    formatter = ResponseFormatterV2(request)
    try:
        value = config_controller.get_cached_config(param_key)
        if value is None:
            return formatter.not_found(message="缓存中未找到该配置")
        return formatter.success(
            data={"param_key": param_key, "param_value": value},
            message="获取缓存配置成功",
            resource_id=param_key,
            resource_type="system_params",
        )
    except Exception as e:
        logger.error(f"获取缓存配置失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="获取缓存配置时发生系统错误")
