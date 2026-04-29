"""
字典类型管理 v2接口
提供字典类型管理的RESTful接口
"""

from typing import List, Optional, Dict, Any
from datetime import datetime
from fastapi import APIRouter, Request, Query, Body
from tortoise.expressions import Q
from tortoise.transactions import in_transaction
from tortoise.exceptions import DoesNotExist, IntegrityError

from app.log import logger
from app.models.system import SysDictType as DictType
from app.models.admin import User
from app.core.dependency import DependAuthPermission, DependAuthPermission as DependAuth
from app.core.response_formatter_v2 import ResponseFormatterV2, APIv2ErrorDetail
from app.core.batch_delete_decorators import require_batch_delete_permission
from app.schemas.system import (
    SysDictTypeCreate,
    SysDictTypeUpdate,
    SysDictTypePatch,
    SysDictTypeBatchCreate,
    SysDictTypeBatchDelete,
)

router = APIRouter()


@router.get("", summary="获取字典类型列表")
async def get_dict_types(
    request: Request,
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页数量"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    type_name: Optional[str] = Query(None, description="字典类型名称"),
    type_code: Optional[str] = Query(None, description="字典类型编码"),
    current_user: User = DependAuthPermission,
):
    formatter = ResponseFormatterV2(request)

    try:
        query = DictType.all()
        query_params = {}

        if search:
            query = query.filter(
                Q(type_name__icontains=search) | Q(type_code__icontains=search) | Q(description__icontains=search)
            )
            query_params["search"] = search

        if type_name:
            query = query.filter(type_name__icontains=type_name)
            query_params["type_name"] = type_name

        if type_code:
            query = query.filter(type_code__icontains=type_code)
            query_params["type_code"] = type_code

        total = await query.count()
        offset = (page - 1) * page_size
        dict_types = await query.offset(offset).limit(page_size).order_by("-created_at")

        data = [
            {
                "id": dt.id,
                "type_name": dt.type_name,
                "type_code": dt.type_code,
                "description": dt.description,
                "created_at": dt.created_at.isoformat() if dt.created_at else None,
                "updated_at": dt.updated_at.isoformat() if dt.updated_at else None,
            }
            for dt in dict_types
        ]

        return formatter.paginated_success(
            data=data,
            total=total,
            page=page,
            page_size=page_size,
            message="获取字典类型列表成功",
            resource_type="dict_types",
            query_params=query_params,
        )
    except Exception as e:
        logger.error(f"获取字典类型列表失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="获取字典类型列表时发生系统错误")


@router.post("", summary="创建字典类型")
async def create_dict_type(
    request: Request, dict_type_data: SysDictTypeCreate, current_user: User = DependAuthPermission
):
    formatter = ResponseFormatterV2(request)

    try:
        async with in_transaction("default"):
            existing = await DictType.get_or_none(type_code=dict_type_data.type_code)
            if existing:
                return formatter.validation_error(
                    message="字典类型编码已存在",
                    details=[
                        APIv2ErrorDetail(
                            field="type_code",
                            code="DUPLICATE_CODE",
                            message="字典类型编码已存在",
                            value=dict_type_data.type_code,
                        )
                    ],
                )

            created = await DictType.create(
                type_name=dict_type_data.type_name,
                type_code=dict_type_data.type_code,
                description=dict_type_data.description,
            )

            return formatter.success(
                data={
                    "id": created.id,
                    "type_name": created.type_name,
                    "type_code": created.type_code,
                    "description": created.description,
                    "created_at": created.created_at.isoformat() if created.created_at else None,
                    "updated_at": created.updated_at.isoformat() if created.updated_at else None,
                },
                message="字典类型创建成功",
                code=201,
                resource_id=str(created.id),
                resource_type="dict_types",
            )
    except IntegrityError as e:
        logger.warning(f"创建字典类型失败: 数据完整性错误 - {str(e)}")
        return formatter.bad_request(message=f"创建字典类型失败: {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"创建字典类型失败: 输入验证错误 - {str(e)}")
        return formatter.bad_request(message=f"创建字典类型失败: {str(e)}")
    except Exception as e:
        logger.error(f"创建字典类型失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="创建字典类型时发生系统错误")


@router.post("/batch", summary="批量创建字典类型")
async def batch_create_dict_types(
    request: Request, batch_data: SysDictTypeBatchCreate, current_user: User = DependAuthPermission
):
    formatter = ResponseFormatterV2(request)

    try:
        async with in_transaction("default"):
            created_data = []
            errors = []

            for index, item in enumerate(batch_data.dict_types):
                try:
                    payload = item.model_dump()
                    required_fields = ["type_name", "type_code"]
                    current_errors = []
                    for field in required_fields:
                        if field not in payload or payload[field] is None:
                            current_errors.append(
                                {
                                    "index": index,
                                    "field": field,
                                    "code": "REQUIRED_FIELD_MISSING",
                                    "message": f"缺少必需字段: {field}",
                                }
                            )
                    if current_errors:
                        errors.extend(current_errors)
                        continue

                    existing = await DictType.get_or_none(type_code=payload["type_code"])
                    if existing:
                        errors.append(
                            {
                                "index": index,
                                "field": "type_code",
                                "code": "DUPLICATE_CODE",
                                "message": "字典类型编码已存在",
                                "value": payload["type_code"],
                            }
                        )
                        continue

                    created = await DictType.create(
                        type_name=payload["type_name"],
                        type_code=payload["type_code"],
                        description=payload.get("description", ""),
                        created_at=datetime.now(),
                        updated_at=datetime.now(),
                    )
                    created_data.append(
                        {
                            "index": index,
                            "id": created.id,
                            "type_name": created.type_name,
                            "type_code": created.type_code,
                            "description": created.description,
                        }
                    )
                except IntegrityError as e:
                    errors.append(
                        {"index": index, "field": "general", "code": "CREATION_ERROR", "message": f"创建失败: {str(e)}"}
                    )
                except (ValueError, TypeError) as e:
                    errors.append(
                        {"index": index, "field": "general", "code": "CREATION_ERROR", "message": f"创建失败: {str(e)}"}
                    )
                except Exception as e:
                    errors.append(
                        {"index": index, "field": "general", "code": "CREATION_ERROR", "message": f"创建失败: {str(e)}"}
                    )

            result = {
                "created_count": len(created_data),
                "error_count": len(errors),
                "created_data": created_data,
                "errors": errors,
            }
            if errors:
                return formatter.validation_error(
                    message=f"批量创建完成，成功: {len(created_data)}，失败: {len(errors)}",
                    details=[
                        APIv2ErrorDetail(
                            field="batch", code="PARTIAL_SUCCESS", message="批量创建存在失败项", value=result
                        )
                    ],
                )
            return formatter.success(data=result, message=f"批量创建成功，共创建 {len(created_data)} 个字典类型")
    except Exception as e:
        logger.error(f"批量创建字典类型失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="批量创建字典类型时发生系统错误")


@router.put("/batch", summary="批量更新字典类型")
async def batch_update_dict_types(
    request: Request,
    updates: List[Dict[str, Any]] = Body(..., description="更新数据列表，每项必须包含id字段"),
    current_user: User = DependAuthPermission,
):
    formatter = ResponseFormatterV2(request)
    try:
        async with in_transaction("default"):
            updated_data = []
            errors = []
            for index, update_info in enumerate(updates):
                try:
                    if "id" not in update_info or update_info["id"] is None:
                        errors.append(
                            {
                                "index": index,
                                "field": "id",
                                "code": "REQUIRED_FIELD_MISSING",
                                "message": "缺少必需字段: id",
                            }
                        )
                        continue
                    dict_type = await DictType.get_or_none(id=update_info["id"])
                    if not dict_type:
                        errors.append(
                            {
                                "index": index,
                                "field": "id",
                                "code": "NOT_FOUND",
                                "message": "字典类型不存在",
                                "value": update_info["id"],
                            }
                        )
                        continue
                    if "type_code" in update_info and update_info["type_code"] != dict_type.type_code:
                        existing = await DictType.get_or_none(type_code=update_info["type_code"])
                        if existing and existing.id != dict_type.id:
                            errors.append(
                                {
                                    "index": index,
                                    "field": "type_code",
                                    "code": "DUPLICATE_CODE",
                                    "message": "字典类型编码已存在",
                                    "value": update_info["type_code"],
                                }
                            )
                            continue
                    update_data = {}
                    if "type_name" in update_info:
                        update_data["type_name"] = update_info["type_name"]
                    if "type_code" in update_info:
                        update_data["type_code"] = update_info["type_code"]
                    if "description" in update_info:
                        update_data["description"] = update_info["description"]
                    if update_data:
                        await dict_type.update_from_dict(update_data)
                        await dict_type.save()
                    updated_data.append(
                        {
                            "index": index,
                            "id": dict_type.id,
                            "type_name": dict_type.type_name,
                            "type_code": dict_type.type_code,
                            "description": dict_type.description,
                        }
                    )
                except Exception as e:
                    errors.append(
                        {"index": index, "field": "general", "code": "UPDATE_ERROR", "message": f"更新失败: {str(e)}"}
                    )
            result = {
                "updated_count": len(updated_data),
                "error_count": len(errors),
                "updated_data": updated_data,
                "errors": errors,
            }
            if errors:
                return formatter.validation_error(
                    message=f"批量更新完成，成功: {len(updated_data)}，失败: {len(errors)}",
                    details=[
                        APIv2ErrorDetail(
                            field="batch", code="PARTIAL_SUCCESS", message="批量更新存在失败项", value=result
                        )
                    ],
                )
            return formatter.success(data=result, message=f"批量更新成功，共更新 {len(updated_data)} 个字典类型")
    except Exception as e:
        logger.error(f"批量更新字典类型失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="批量更新字典类型时发生系统错误")


@router.delete("/batch", summary="批量删除字典类型")
@require_batch_delete_permission("dict_type")
async def batch_delete_dict_types(
    request: Request, batch_request: SysDictTypeBatchDelete, current_user: User = DependAuthPermission
):
    formatter = ResponseFormatterV2(request)
    try:
        from app.services.batch_delete_service import dict_type_batch_delete_service

        ids = batch_request.ids
        if len(ids) == 0:
            return formatter.validation_error(
                message="ID列表不能为空",
                details=[APIv2ErrorDetail(field="ids", code="EMPTY_LIST", message="ID列表不能为空", value=ids)],
            )

        async with in_transaction("default"):
            result = await dict_type_batch_delete_service.batch_delete(ids=ids)
            if result.failed_count == 0:
                message = f"成功删除 {result.deleted_count} 个字典类型"
            elif result.deleted_count == 0:
                failed_reasons = [item.reason for item in result.failed]
                message = f"删除失败：{'; '.join(failed_reasons)}"
            else:
                failed_details = [f"{item.name or item.id}：{item.reason}" for item in result.failed]
                message = f"批量删除完成：成功删除 {result.deleted_count} 个，失败 {result.failed_count} 个字典类型。失败原因：{'; '.join(failed_details)}"
            return formatter.success(data=result.model_dump(), message=message, resource_type="dict_types")
    except Exception as e:
        logger.error(f"批量删除字典类型失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="批量删除字典类型时发生系统错误")


@router.get("/{dict_type_id}", summary="获取字典类型详情", dependencies=[DependAuthPermission])
async def get_dict_type(dict_type_id: int, request: Request, current_user: User = DependAuthPermission):
    formatter = ResponseFormatterV2(request)
    try:
        dict_type = await DictType.get_or_none(id=dict_type_id)
        if not dict_type:
            return formatter.not_found(message="字典类型不存在")
        return formatter.success(
            data={
                "id": dict_type.id,
                "type_name": dict_type.type_name,
                "type_code": dict_type.type_code,
                "description": dict_type.description,
                "created_at": dict_type.created_at.isoformat() if dict_type.created_at else None,
                "updated_at": dict_type.updated_at.isoformat() if dict_type.updated_at else None,
            },
            message="获取字典类型详情成功",
            resource_id=str(dict_type_id),
            resource_type="dict_types",
        )
    except Exception as e:
        logger.error(f"获取字典类型详情失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="获取字典类型详情时发生系统错误")


@router.put("/{dict_type_id}", summary="更新字典类型")
async def update_dict_type(
    request: Request, dict_type_id: int, dict_type_data: SysDictTypeUpdate, current_user: User = DependAuthPermission
):
    formatter = ResponseFormatterV2(request)
    try:
        async with in_transaction("default"):
            existing = await DictType.get_or_none(id=dict_type_id)
            if not existing:
                return formatter.not_found(message="字典类型不存在")
            if dict_type_data.type_code and dict_type_data.type_code != existing.type_code:
                conflict = await DictType.get_or_none(type_code=dict_type_data.type_code)
                if conflict and conflict.id != dict_type_id:
                    return formatter.validation_error(
                        message="字典类型编码已存在",
                        details=[
                            APIv2ErrorDetail(
                                field="type_code",
                                code="DUPLICATE_CODE",
                                message="字典类型编码已存在",
                                value=dict_type_data.type_code,
                            )
                        ],
                    )
            update_data = {}
            if dict_type_data.type_name is not None:
                update_data["type_name"] = dict_type_data.type_name
            if dict_type_data.type_code is not None:
                update_data["type_code"] = dict_type_data.type_code
            if dict_type_data.description is not None:
                update_data["description"] = dict_type_data.description
            if update_data:
                await existing.update_from_dict(update_data)
                await existing.save()
            return formatter.success(
                data={
                    "id": existing.id,
                    "type_name": existing.type_name,
                    "type_code": existing.type_code,
                    "description": existing.description,
                    "created_at": existing.created_at.isoformat() if existing.created_at else None,
                    "updated_at": existing.updated_at.isoformat() if existing.updated_at else None,
                },
                message="字典类型更新成功",
                resource_id=str(dict_type_id),
                resource_type="dict_types",
            )
    except IntegrityError as e:
        return formatter.bad_request(message=f"更新字典类型失败: {str(e)}")
    except Exception as e:
        logger.error(f"更新字典类型失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="更新字典类型时发生系统错误")


@router.patch("/{dict_type_id}", summary="部分更新字典类型")
async def patch_dict_type(
    request: Request, dict_type_id: int, dict_type_data: SysDictTypePatch, current_user: User = DependAuthPermission
):
    formatter = ResponseFormatterV2(request)
    try:
        async with in_transaction("default"):
            existing = await DictType.get_or_none(id=dict_type_id)
            if not existing:
                return formatter.not_found(message="字典类型不存在")
            if dict_type_data.type_code and dict_type_data.type_code != existing.type_code:
                conflict = await DictType.get_or_none(type_code=dict_type_data.type_code)
                if conflict and conflict.id != dict_type_id:
                    return formatter.validation_error(
                        message="字典类型编码已存在",
                        details=[
                            APIv2ErrorDetail(
                                field="type_code",
                                code="DUPLICATE_CODE",
                                message="字典类型编码已存在",
                                value=dict_type_data.type_code,
                            )
                        ],
                    )
            update_data = {}
            if dict_type_data.type_name is not None:
                update_data["type_name"] = dict_type_data.type_name
            if dict_type_data.type_code is not None:
                update_data["type_code"] = dict_type_data.type_code
            if dict_type_data.description is not None:
                update_data["description"] = dict_type_data.description
            if not update_data:
                return formatter.validation_error(
                    message="至少需要提供一个要更新的字段",
                    details=[
                        APIv2ErrorDetail(
                            field="body", code="NO_UPDATE_FIELDS", message="请提供至少一个要更新的字段", value=None
                        )
                    ],
                )
            await existing.update_from_dict(update_data)
            await existing.save()
            return formatter.success(
                data={
                    "id": existing.id,
                    "type_name": existing.type_name,
                    "type_code": existing.type_code,
                    "description": existing.description,
                    "created_at": existing.created_at.isoformat() if existing.created_at else None,
                    "updated_at": existing.updated_at.isoformat() if existing.updated_at else None,
                },
                message="字典类型部分更新成功",
                resource_id=str(dict_type_id),
                resource_type="dict_types",
            )
    except IntegrityError as e:
        return formatter.bad_request(message=f"部分更新字典类型失败: {str(e)}")
    except Exception as e:
        logger.error(f"部分更新字典类型失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="部分更新字典类型时发生系统错误")


@router.delete("/{dict_type_id}", summary="删除字典类型", dependencies=[DependAuthPermission])
async def delete_dict_type(dict_type_id: int, request: Request, current_user: User = DependAuthPermission):
    formatter = ResponseFormatterV2(request)
    try:
        async with in_transaction("default"):
            dict_type = await DictType.get_or_none(id=dict_type_id)
            if not dict_type:
                return formatter.not_found(message="字典类型不存在")
            from app.models.system import SysDictData as DictData

            data_count = await DictData.filter(dict_type_id=dict_type_id).count()
            if data_count > 0:
                return formatter.validation_error(
                    message="无法删除字典类型，存在关联的字典数据",
                    details=[
                        APIv2ErrorDetail(
                            field="dict_type_id",
                            code="HAS_RELATED_DATA",
                            message=f"该字典类型下有 {data_count} 条字典数据",
                            value=dict_type_id,
                        )
                    ],
                )
            await dict_type.delete()
            return formatter.success(message="字典类型删除成功", code=204)
    except IntegrityError as e:
        return formatter.bad_request(message=f"删除字典类型失败: {str(e)}")
    except Exception as e:
        logger.error(f"删除字典类型失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return formatter.internal_error(message="删除字典类型时发生系统错误")
