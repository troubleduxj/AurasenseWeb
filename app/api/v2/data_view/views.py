# -*- coding: utf-8 -*-
"""
数据视图管理 API

提供数据视图的 CRUD 操作接口
"""

from typing import Optional, List
from fastapi import APIRouter, Depends, Request, Query, Path, Body
from tortoise.exceptions import IntegrityError

from app.models.data_view import DataView, ViewFieldMapping
from app.models.admin import User
from app.core.dependency import DependAuthPermission as DependAuth
from app.core.response_formatter_v2 import create_formatter
from app.services.data_view import data_view_query_engine
from app.log import logger

from .schemas import (
    DataViewCreate,
    DataViewUpdate,
    DataViewResponse,
    DataViewListResponse,
    FieldMappingCreate,
    FieldMappingUpdate,
    FieldMappingResponse
)

router = APIRouter()


# ==================== 数据视图 CRUD ====================

@router.post("/", summary="创建数据视图")
async def create_data_view(
    request: Request,
    data: DataViewCreate = Body(...),
    current_user: User = DependAuth
):
    """
    创建数据视图
    
    **功能说明**:
    - 创建新的数据视图定义
    - 支持同时创建字段映射
    - 视图编码必须唯一
    
    **请求体示例**:
    ```json
    {
      "view_name": "焊接工作站综合视图",
      "view_code": "welding_station_view",
      "description": "焊接工作站的综合数据视图",
      "device_type_code": "WELDING_STATION",
      "view_type": "composite",
      "cache_enabled": true,
      "cache_ttl": 60,
      "field_mappings": [
        {
          "field_name": "temperature",
          "field_alias": "温度",
          "field_type": "float",
          "data_source": "tdengine",
          "source_table": "st_welding",
          "source_field": "temp",
          "sort_order": 1
        }
      ]
    }
    ```
    """
    formatter = create_formatter(request)
    
    try:
        logger.info(f"[DataViewAPI] 创建数据视图: {data.view_code}")
        
        # 检查编码是否已存在
        existing = await DataView.filter(view_code=data.view_code).first()
        if existing:
            return formatter.error(
                message=f"视图编码已存在: {data.view_code}",
                code=400,
                error_type="DuplicateError"
            )
        
        # 创建视图
        view = await DataView.create(
            view_name=data.view_name,
            view_code=data.view_code,
            description=data.description,
            device_type_code=data.device_type_code,
            view_type=data.view_type,
            cache_enabled=data.cache_enabled,
            cache_ttl=data.cache_ttl,
            is_active=data.is_active,
            component_bindings=[b.model_dump() for b in data.component_bindings] if data.component_bindings else [],
            created_by=current_user.id,
            updated_by=current_user.id
        )
        
        # 创建字段映射
        for mapping_data in data.field_mappings:
            await ViewFieldMapping.create(
                data_view=view,
                **mapping_data.model_dump()
            )
        
        # 重新查询以获取完整数据
        view = await DataView.filter(id=view.id).prefetch_related("field_mappings").first()
        
        return formatter.success(
            data=await _view_to_response(view),
            message="数据视图创建成功",
            code=201
        )
        
    except IntegrityError as e:
        logger.error(f"[DataViewAPI] 创建视图失败 - 数据完整性错误: {e}")
        return formatter.error(
            message="数据完整性错误，请检查输入",
            code=400,
            error_type="IntegrityError"
        )
    except Exception as e:
        logger.error(f"[DataViewAPI] 创建视图异常: {e}", exc_info=True)
        return formatter.internal_error(f"创建数据视图失败: {str(e)}")


@router.get("/", summary="获取数据视图列表")
async def list_data_views(
    request: Request,
    device_type_code: Optional[str] = Query(None, description="设备分类编码筛选"),
    view_type: Optional[str] = Query(None, description="视图类型筛选"),
    is_active: Optional[bool] = Query(None, description="激活状态筛选"),
    keyword: Optional[str] = Query(None, description="关键词搜索（名称/编码）"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = DependAuth
):
    """
    获取数据视图列表
    
    **功能说明**:
    - 支持分页查询
    - 支持按设备分类、视图类型、激活状态筛选
    - 支持关键词搜索
    """
    formatter = create_formatter(request)
    
    try:
        from tortoise.expressions import Q
        
        # 构建查询
        query = DataView.all()
        
        if device_type_code:
            query = query.filter(device_type_code=device_type_code)
        
        if view_type:
            query = query.filter(view_type=view_type)
        
        if is_active is not None:
            query = query.filter(is_active=is_active)
        
        if keyword:
            query = query.filter(
                Q(view_name__icontains=keyword) | Q(view_code__icontains=keyword)
            )
        
        # 获取总数
        total = await query.count()
        
        # 分页查询
        offset = (page - 1) * page_size
        views = await query.offset(offset).limit(page_size).prefetch_related("field_mappings").order_by("-created_at")
        
        # 构建响应
        items = []
        for view in views:
            field_count = await view.field_mappings.filter(is_active=True).count()
            items.append({
                "id": view.id,
                "view_name": view.view_name,
                "view_code": view.view_code,
                "description": view.description,
                "device_type_code": view.device_type_code,
                "view_type": view.view_type,
                "cache_enabled": view.cache_enabled,
                "is_active": view.is_active,
                "component_bindings": view.component_bindings or [],
                "field_count": field_count,
                "created_at": view.created_at.isoformat() if view.created_at else None,
                "updated_at": view.updated_at.isoformat() if view.updated_at else None
            })
        
        return formatter.paginated_success(
            data=items,
            total=total,
            page=page,
            page_size=page_size,
            message="获取数据视图列表成功"
        )
        
    except Exception as e:
        logger.error(f"[DataViewAPI] 获取视图列表异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取数据视图列表失败: {str(e)}")


@router.get("/{view_code}", summary="获取数据视图详情")
async def get_data_view(
    request: Request,
    view_code: str = Path(..., description="视图编码"),
    current_user: User = DependAuth
):
    """
    获取数据视图详情
    
    **功能说明**:
    - 根据视图编码获取完整的视图定义
    - 包含所有字段映射配置
    """
    formatter = create_formatter(request)
    
    try:
        view = await DataView.filter(view_code=view_code).prefetch_related("field_mappings").first()
        
        if not view:
            return formatter.not_found(f"视图不存在: {view_code}", "DataView")
        
        return formatter.success(
            data=await _view_to_response(view),
            message="获取数据视图详情成功"
        )
        
    except Exception as e:
        logger.error(f"[DataViewAPI] 获取视图详情异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取数据视图详情失败: {str(e)}")


@router.put("/{view_code}", summary="更新数据视图")
async def update_data_view(
    request: Request,
    view_code: str = Path(..., description="视图编码"),
    data: DataViewUpdate = Body(...),
    current_user: User = DependAuth
):
    """
    更新数据视图
    
    **功能说明**:
    - 更新视图基本信息
    - 如果提供 field_mappings，将完整替换现有映射
    - 更新后自动清除相关缓存
    """
    formatter = create_formatter(request)
    
    try:
        view = await DataView.filter(view_code=view_code).first()
        
        if not view:
            return formatter.not_found(f"视图不存在: {view_code}", "DataView")
        
        # 更新基本信息
        update_data = data.model_dump(exclude_unset=True, exclude={"field_mappings", "component_bindings"})
        update_data["updated_by"] = current_user.id
        
        for key, value in update_data.items():
            setattr(view, key, value)
        
        # 更新组件绑定
        if data.component_bindings is not None:
            view.component_bindings = [b.model_dump() for b in data.component_bindings]
        
        await view.save()
        
        # 如果提供了字段映射，完整替换
        if data.field_mappings is not None:
            # 删除现有映射
            await ViewFieldMapping.filter(data_view=view).delete()
            
            # 创建新映射
            for mapping_data in data.field_mappings:
                await ViewFieldMapping.create(
                    data_view=view,
                    **mapping_data.model_dump()
                )
        
        # 清除缓存
        await data_view_query_engine.invalidate_cache(view_code)
        
        # 重新查询
        view = await DataView.filter(id=view.id).prefetch_related("field_mappings").first()
        
        return formatter.success(
            data=await _view_to_response(view),
            message="数据视图更新成功"
        )
        
    except Exception as e:
        logger.error(f"[DataViewAPI] 更新视图异常: {e}", exc_info=True)
        return formatter.internal_error(f"更新数据视图失败: {str(e)}")


@router.delete("/{view_code}", summary="删除数据视图")
async def delete_data_view(
    request: Request,
    view_code: str = Path(..., description="视图编码"),
    current_user: User = DependAuth
):
    """
    删除数据视图
    
    **功能说明**:
    - 删除视图及其所有字段映射（级联删除）
    - 删除后自动清除相关缓存
    """
    formatter = create_formatter(request)
    
    try:
        view = await DataView.filter(view_code=view_code).first()
        
        if not view:
            return formatter.not_found(f"视图不存在: {view_code}", "DataView")
        
        # 清除缓存
        await data_view_query_engine.invalidate_cache(view_code)
        
        # 删除视图（字段映射会级联删除）
        await view.delete()
        
        return formatter.success(
            data={"view_code": view_code, "deleted": True},
            message="数据视图删除成功"
        )
        
    except Exception as e:
        logger.error(f"[DataViewAPI] 删除视图异常: {e}", exc_info=True)
        return formatter.internal_error(f"删除数据视图失败: {str(e)}")


# ==================== 字段映射管理 ====================

@router.post("/{view_code}/fields", summary="添加字段映射")
async def add_field_mapping(
    request: Request,
    view_code: str = Path(..., description="视图编码"),
    data: FieldMappingCreate = Body(...),
    current_user: User = DependAuth
):
    """
    为数据视图添加字段映射
    """
    formatter = create_formatter(request)
    
    try:
        view = await DataView.filter(view_code=view_code).first()
        
        if not view:
            return formatter.not_found(f"视图不存在: {view_code}", "DataView")
        
        # 检查字段名是否已存在
        existing = await ViewFieldMapping.filter(
            data_view=view,
            field_name=data.field_name
        ).first()
        
        if existing:
            return formatter.error(
                message=f"字段名已存在: {data.field_name}",
                code=400,
                error_type="DuplicateError"
            )
        
        # 创建字段映射
        mapping = await ViewFieldMapping.create(
            data_view=view,
            **data.model_dump()
        )
        
        # 清除缓存
        await data_view_query_engine.invalidate_cache(view_code)
        
        return formatter.success(
            data=await _mapping_to_response(mapping),
            message="字段映射添加成功",
            code=201
        )
        
    except Exception as e:
        logger.error(f"[DataViewAPI] 添加字段映射异常: {e}", exc_info=True)
        return formatter.internal_error(f"添加字段映射失败: {str(e)}")


@router.put("/{view_code}/fields/{field_id}", summary="更新字段映射")
async def update_field_mapping(
    request: Request,
    view_code: str = Path(..., description="视图编码"),
    field_id: int = Path(..., description="字段映射ID"),
    data: FieldMappingUpdate = Body(...),
    current_user: User = DependAuth
):
    """
    更新字段映射
    """
    formatter = create_formatter(request)
    
    try:
        view = await DataView.filter(view_code=view_code).first()
        
        if not view:
            return formatter.not_found(f"视图不存在: {view_code}", "DataView")
        
        mapping = await ViewFieldMapping.filter(id=field_id, data_view=view).first()
        
        if not mapping:
            return formatter.not_found(f"字段映射不存在: {field_id}", "ViewFieldMapping")
        
        # 更新字段
        update_data = data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(mapping, key, value)
        
        await mapping.save()
        
        # 清除缓存
        await data_view_query_engine.invalidate_cache(view_code)
        
        return formatter.success(
            data=await _mapping_to_response(mapping),
            message="字段映射更新成功"
        )
        
    except Exception as e:
        logger.error(f"[DataViewAPI] 更新字段映射异常: {e}", exc_info=True)
        return formatter.internal_error(f"更新字段映射失败: {str(e)}")


@router.delete("/{view_code}/fields/{field_id}", summary="删除字段映射")
async def delete_field_mapping(
    request: Request,
    view_code: str = Path(..., description="视图编码"),
    field_id: int = Path(..., description="字段映射ID"),
    current_user: User = DependAuth
):
    """
    删除字段映射
    """
    formatter = create_formatter(request)
    
    try:
        view = await DataView.filter(view_code=view_code).first()
        
        if not view:
            return formatter.not_found(f"视图不存在: {view_code}", "DataView")
        
        mapping = await ViewFieldMapping.filter(id=field_id, data_view=view).first()
        
        if not mapping:
            return formatter.not_found(f"字段映射不存在: {field_id}", "ViewFieldMapping")
        
        await mapping.delete()
        
        # 清除缓存
        await data_view_query_engine.invalidate_cache(view_code)
        
        return formatter.success(
            data={"field_id": field_id, "deleted": True},
            message="字段映射删除成功"
        )
        
    except Exception as e:
        logger.error(f"[DataViewAPI] 删除字段映射异常: {e}", exc_info=True)
        return formatter.internal_error(f"删除字段映射失败: {str(e)}")


# ==================== 辅助函数 ====================

async def _view_to_response(view: DataView) -> dict:
    """将视图模型转换为响应字典"""
    field_mappings = await view.field_mappings.all().order_by("sort_order")
    
    return {
        "id": view.id,
        "view_name": view.view_name,
        "view_code": view.view_code,
        "description": view.description,
        "device_type_code": view.device_type_code,
        "view_type": view.view_type,
        "cache_enabled": view.cache_enabled,
        "cache_ttl": view.cache_ttl,
        "is_active": view.is_active,
        "component_bindings": view.component_bindings or [],
        "created_by": view.created_by,
        "updated_by": view.updated_by,
        "created_at": view.created_at.isoformat() if view.created_at else None,
        "updated_at": view.updated_at.isoformat() if view.updated_at else None,
        "field_mappings": [await _mapping_to_response(m) for m in field_mappings]
    }


async def _mapping_to_response(mapping: ViewFieldMapping) -> dict:
    """将字段映射模型转换为响应字典"""
    return {
        "id": mapping.id,
        "data_view_id": mapping.data_view_id,
        "field_name": mapping.field_name,
        "field_alias": mapping.field_alias,
        "field_type": mapping.field_type,
        "data_source": mapping.data_source,
        "source_table": mapping.source_table,
        "source_field": mapping.source_field,
        "join_condition": mapping.join_condition,
        "compute_expression": mapping.compute_expression,
        "compute_dependencies": mapping.compute_dependencies,
        "aggregation_type": mapping.aggregation_type,
        "aggregation_scope": mapping.aggregation_scope,
        "display_config": mapping.display_config,
        "sort_order": mapping.sort_order,
        "is_active": mapping.is_active,
        "created_at": mapping.created_at.isoformat() if mapping.created_at else None,
        "updated_at": mapping.updated_at.isoformat() if mapping.updated_at else None
    }
