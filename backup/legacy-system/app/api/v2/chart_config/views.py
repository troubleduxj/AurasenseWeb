# -*- coding: utf-8 -*-
"""
图表配置 CRUD API

提供图表配置的创建、读取、更新、删除操作接口

Validates: Requirements 7.1, 7.2, 7.3, 7.4, 7.5, 8.1, 8.2, 8.3, 8.4, 8.5
"""

import time
from typing import Optional
from datetime import datetime
from fastapi import APIRouter, Request, Query, Path, Body
from tortoise.exceptions import IntegrityError
from tortoise.expressions import Q

from app.models.chart_config import ChartConfig
from app.models.data_view import DataView
from app.models.admin import User
from app.core.dependency import DependAuth
from app.core.response_formatter_v2 import create_formatter
from app.log import logger
from app.services.data_view.query_engine import data_view_query_engine

from .schemas import (
    ChartConfigCreate,
    ChartConfigUpdate,
    ChartConfigResponse,
    ChartConfigListResponse,
)

router = APIRouter()


# ==================== 图表配置 CRUD ====================

@router.get("/", summary="获取图表配置列表")
async def list_chart_configs(
    request: Request,
    chart_type: Optional[str] = Query(None, description="图表类型筛选"),
    data_view_code: Optional[str] = Query(None, description="数据视图编码筛选"),
    is_active: Optional[bool] = Query(None, description="激活状态筛选"),
    keyword: Optional[str] = Query(None, description="关键词搜索（名称/编码）"),
    page: int = Query(1, ge=1, description="页码"),
    page_size: int = Query(20, ge=1, le=100, description="每页数量"),
    current_user: User = DependAuth
):
    """
    获取图表配置列表
    
    **功能说明**:
    - 支持分页查询
    - 支持按图表类型、数据视图编码、激活状态筛选
    - 支持关键词搜索（名称/编码）
    
    **Validates: Requirement 7.1**
    """
    formatter = create_formatter(request)
    
    try:
        # 构建查询
        query = ChartConfig.all()
        
        if chart_type:
            query = query.filter(chart_type=chart_type)
        
        if data_view_code:
            query = query.filter(data_view_code=data_view_code)
        
        if is_active is not None:
            query = query.filter(is_active=is_active)
        
        if keyword:
            query = query.filter(
                Q(chart_name__icontains=keyword) | Q(chart_code__icontains=keyword)
            )
        
        # 获取总数
        total = await query.count()
        
        # 分页查询
        offset = (page - 1) * page_size
        configs = await query.offset(offset).limit(page_size).order_by("-created_at")
        
        # 构建响应
        items = [_config_to_list_response(config) for config in configs]
        
        return formatter.paginated_success(
            data=items,
            total=total,
            page=page,
            page_size=page_size,
            message="获取图表配置列表成功",
            resource_type="chart-configs"
        )
        
    except Exception as e:
        logger.error(f"[ChartConfigAPI] 获取配置列表异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取图表配置列表失败: {str(e)}")


@router.get("/{chart_code}", summary="获取图表配置详情")
async def get_chart_config(
    request: Request,
    chart_code: str = Path(..., description="图表编码"),
    current_user: User = DependAuth
):
    """
    获取图表配置详情
    
    **功能说明**:
    - 根据图表编码获取完整的图表配置
    - 包含所有轴配置、系列配置、阈值线等
    
    **Validates: Requirement 7.2**
    """
    formatter = create_formatter(request)
    
    try:
        config = await ChartConfig.filter(chart_code=chart_code).first()
        
        if not config:
            return formatter.not_found(
                message=f"图表配置不存在: {chart_code}",
                resource_type="ChartConfig"
            )
        
        return formatter.success(
            data=_config_to_response(config),
            message="获取图表配置详情成功",
            resource_type="chart-configs",
            resource_id=chart_code
        )
        
    except Exception as e:
        logger.error(f"[ChartConfigAPI] 获取配置详情异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取图表配置详情失败: {str(e)}")


@router.post("/", summary="创建图表配置")
async def create_chart_config(
    request: Request,
    data: ChartConfigCreate = Body(...),
    current_user: User = DependAuth
):
    """
    创建图表配置
    
    **功能说明**:
    - 创建新的图表配置
    - 图表编码必须唯一
    - 关联的数据视图必须存在
    
    **请求体示例**:
    ```json
    {
      "chart_code": "welding_temp_trend",
      "chart_name": "焊接温度趋势图",
      "chart_type": "line",
      "data_view_code": "welding_station_view",
      "description": "显示焊接工位的温度变化趋势",
      "x_axis_config": {
        "type": "time",
        "field": "time"
      },
      "y_axis_config": {
        "type": "value",
        "name": "温度 (°C)",
        "min": 0,
        "max": 100
      },
      "series_config": [
        {
          "name": "实际温度",
          "field": "temperature",
          "type": "line",
          "smooth": true,
          "color": "#5470c6"
        }
      ],
      "threshold_lines": [
        {
          "name": "高温告警",
          "value": 80,
          "color": "#ee6666",
          "lineStyle": {"type": "dashed"}
        }
      ],
      "default_time_range": "24h",
      "default_interval": "1h",
      "refresh_interval": 30,
      "is_active": true
    }
    ```
    
    **Validates: Requirement 7.3**
    """
    formatter = create_formatter(request)
    
    try:
        logger.info(f"[ChartConfigAPI] 创建图表配置: {data.chart_code}")
        
        # 检查编码是否已存在
        existing = await ChartConfig.filter(chart_code=data.chart_code).first()
        if existing:
            return formatter.conflict(
                message=f"图表配置编码已存在: {data.chart_code}",
                suggestion="请使用不同的图表编码"
            )
        
        # 验证关联的数据视图是否存在
        data_view = await DataView.filter(view_code=data.data_view_code).first()
        if not data_view:
            return formatter.bad_request(
                message=f"关联的数据视图不存在: {data.data_view_code}",
                suggestion="请先创建数据视图或使用已存在的数据视图编码"
            )
        
        # 创建图表配置
        config = await ChartConfig.create(
            chart_code=data.chart_code,
            chart_name=data.chart_name,
            chart_type=data.chart_type,
            data_view_code=data.data_view_code,
            description=data.description,
            x_axis_config=data.x_axis_config,
            y_axis_config=data.y_axis_config,
            series_config=data.series_config,
            legend_config=data.legend_config,
            tooltip_config=data.tooltip_config,
            threshold_lines=data.threshold_lines,
            default_time_range=data.default_time_range,
            default_interval=data.default_interval,
            refresh_interval=data.refresh_interval,
            is_active=data.is_active,
            created_by=current_user.id,
            updated_by=current_user.id
        )
        
        logger.info(f"[ChartConfigAPI] 图表配置创建成功: {config.chart_code}")
        
        return formatter.created(
            data=_config_to_response(config),
            message="图表配置创建成功",
            resource_type="chart-configs",
            resource_id=config.chart_code
        )
        
    except IntegrityError as e:
        logger.error(f"[ChartConfigAPI] 创建配置失败 - 数据完整性错误: {e}")
        return formatter.error(
            message="数据完整性错误，请检查输入",
            code=400,
            error_type="IntegrityError"
        )
    except Exception as e:
        logger.error(f"[ChartConfigAPI] 创建配置异常: {e}", exc_info=True)
        return formatter.internal_error(f"创建图表配置失败: {str(e)}")


@router.put("/{chart_code}", summary="更新图表配置")
async def update_chart_config(
    request: Request,
    chart_code: str = Path(..., description="图表编码"),
    data: ChartConfigUpdate = Body(...),
    current_user: User = DependAuth
):
    """
    更新图表配置
    
    **功能说明**:
    - 更新图表配置信息
    - 支持部分更新（只更新提供的字段）
    - 如果更新 data_view_code，需验证新的数据视图存在
    
    **请求体示例**:
    ```json
    {
      "chart_name": "更新后的图表名称",
      "refresh_interval": 60,
      "is_active": true
    }
    ```
    
    **Validates: Requirement 7.4**
    """
    formatter = create_formatter(request)
    
    try:
        config = await ChartConfig.filter(chart_code=chart_code).first()
        
        if not config:
            return formatter.not_found(
                message=f"图表配置不存在: {chart_code}",
                resource_type="ChartConfig"
            )
        
        # 如果更新 data_view_code，验证新的数据视图存在
        if data.data_view_code is not None:
            data_view = await DataView.filter(view_code=data.data_view_code).first()
            if not data_view:
                return formatter.bad_request(
                    message=f"关联的数据视图不存在: {data.data_view_code}",
                    suggestion="请使用已存在的数据视图编码"
                )
        
        # 更新字段
        update_data = data.model_dump(exclude_unset=True)
        update_data["updated_by"] = current_user.id
        
        for key, value in update_data.items():
            setattr(config, key, value)
        
        await config.save()
        
        logger.info(f"[ChartConfigAPI] 图表配置更新成功: {chart_code}")
        
        return formatter.success(
            data=_config_to_response(config),
            message="图表配置更新成功",
            resource_type="chart-configs",
            resource_id=chart_code
        )
        
    except Exception as e:
        logger.error(f"[ChartConfigAPI] 更新配置异常: {e}", exc_info=True)
        return formatter.internal_error(f"更新图表配置失败: {str(e)}")


@router.delete("/{chart_code}", summary="删除图表配置")
async def delete_chart_config(
    request: Request,
    chart_code: str = Path(..., description="图表编码"),
    current_user: User = DependAuth
):
    """
    删除图表配置
    
    **功能说明**:
    - 根据图表编码删除图表配置
    - 删除操作不可恢复
    
    **Validates: Requirement 7.5**
    """
    formatter = create_formatter(request)
    
    try:
        config = await ChartConfig.filter(chart_code=chart_code).first()
        
        if not config:
            return formatter.not_found(
                message=f"图表配置不存在: {chart_code}",
                resource_type="ChartConfig"
            )
        
        await config.delete()
        
        logger.info(f"[ChartConfigAPI] 图表配置删除成功: {chart_code}")
        
        return formatter.success(
            data={"chart_code": chart_code, "deleted": True},
            message="图表配置删除成功"
        )
        
    except Exception as e:
        logger.error(f"[ChartConfigAPI] 删除配置异常: {e}", exc_info=True)
        return formatter.internal_error(f"删除图表配置失败: {str(e)}")


# ==================== 图表数据查询 ====================

@router.get("/{chart_code}/data", summary="获取图表数据")
async def get_chart_data(
    request: Request,
    chart_code: str = Path(..., description="图表编码"),
    device_code: str = Query(..., description="设备编码"),
    time_range: Optional[str] = Query(
        None, 
        description="时间范围快捷方式: 1m/5m/15m/1h/6h/24h/7d/30d"
    ),
    start_time: Optional[datetime] = Query(
        None, 
        description="开始时间（ISO 8601 格式）"
    ),
    end_time: Optional[datetime] = Query(
        None, 
        description="结束时间（ISO 8601 格式）"
    ),
    interval: Optional[str] = Query(
        None, 
        description="时间聚合间隔: 1m/5m/15m/1h/6h/1d"
    ),
    current_user: User = DependAuth
):
    """
    获取图表数据
    
    **功能说明**:
    - 根据图表配置查询关联数据视图的数据
    - 支持时间范围查询和时间聚合
    - 返回数据点和完整的图表配置
    - 包含阈值线配置用于前端渲染
    
    **参数说明**:
    - `device_code`: 必填，指定要查询的设备
    - `time_range`: 时间范围快捷方式，如 "24h" 表示最近24小时
    - `start_time`/`end_time`: 精确时间范围，与 time_range 二选一
    - `interval`: 时间聚合间隔，指定后返回聚合数据
    
    **返回格式**:
    ```json
    {
        "chart_config": {...},
        "data": [...],
        "threshold_lines": [...],
        "from_cache": false,
        "execution_time_ms": 120
    }
    ```
    
    **Validates: Requirements 8.1, 8.2, 8.3, 8.4, 8.5**
    """
    formatter = create_formatter(request)
    query_start_time = time.time()
    
    try:
        logger.info(
            f"[ChartConfigAPI] 获取图表数据: chart={chart_code}, "
            f"device={device_code}, time_range={time_range}, interval={interval}"
        )
        
        # 1. 获取图表配置
        config = await ChartConfig.filter(chart_code=chart_code).first()
        
        if not config:
            return formatter.not_found(
                message=f"图表配置不存在: {chart_code}",
                resource_type="ChartConfig"
            )
        
        if not config.is_active:
            return formatter.bad_request(
                message=f"图表配置未激活: {chart_code}",
                suggestion="请先激活图表配置"
            )
        
        # 2. 验证关联的数据视图存在
        data_view = await DataView.filter(view_code=config.data_view_code).first()
        if not data_view:
            return formatter.bad_request(
                message=f"关联的数据视图不存在: {config.data_view_code}",
                suggestion="请检查图表配置的数据视图关联"
            )
        
        # 3. 使用默认值（如果未指定参数）
        effective_time_range = time_range or config.default_time_range
        effective_interval = interval or config.default_interval
        
        # 4. 调用查询引擎获取数据
        try:
            query_result = await data_view_query_engine.query(
                view_code=config.data_view_code,
                device_code=device_code,
                time_range=effective_time_range,
                start_time=start_time,
                end_time=end_time,
                interval=effective_interval
            )
        except ValueError as e:
            # 时间参数验证错误
            return formatter.bad_request(
                message=str(e),
                suggestion="请检查时间参数格式"
            )
        
        # 5. 提取数据点
        # 根据查询类型，数据可能在 time_series 或 data 字段中
        data_points = query_result.get('time_series', [])
        if not data_points:
            # 如果没有时间序列数据，尝试从 data 字段获取
            single_data = query_result.get('data')
            if single_data:
                data_points = [single_data]
        
        # 6. 构建图表配置响应
        chart_config_response = _config_to_response(config)
        
        # 7. 计算执行时间
        execution_time_ms = int((time.time() - query_start_time) * 1000)
        
        # 8. 构建响应数据
        response_data = {
            "chart_config": chart_config_response,
            "data": data_points,
            "threshold_lines": config.threshold_lines,
            "from_cache": query_result.get('from_cache', False),
            "execution_time_ms": execution_time_ms
        }
        
        logger.info(
            f"[ChartConfigAPI] 图表数据查询成功: chart={chart_code}, "
            f"records={len(data_points)}, 耗时 {execution_time_ms}ms"
        )
        
        return formatter.success(
            data=response_data,
            message="获取图表数据成功",
            resource_type="chart-data",
            resource_id=chart_code
        )
        
    except Exception as e:
        logger.error(f"[ChartConfigAPI] 获取图表数据异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取图表数据失败: {str(e)}")


# ==================== 辅助函数 ====================

def _config_to_response(config: ChartConfig) -> dict:
    """将图表配置模型转换为完整响应字典"""
    return {
        "id": config.id,
        "chart_code": config.chart_code,
        "chart_name": config.chart_name,
        "chart_type": config.chart_type,
        "data_view_code": config.data_view_code,
        "description": config.description,
        "x_axis_config": config.x_axis_config,
        "y_axis_config": config.y_axis_config,
        "series_config": config.series_config,
        "legend_config": config.legend_config,
        "tooltip_config": config.tooltip_config,
        "threshold_lines": config.threshold_lines,
        "default_time_range": config.default_time_range,
        "default_interval": config.default_interval,
        "refresh_interval": config.refresh_interval,
        "is_active": config.is_active,
        "created_by": config.created_by,
        "updated_by": config.updated_by,
        "created_at": config.created_at.isoformat() if config.created_at else None,
        "updated_at": config.updated_at.isoformat() if config.updated_at else None,
    }


def _config_to_list_response(config: ChartConfig) -> dict:
    """将图表配置模型转换为列表项响应字典"""
    return {
        "id": config.id,
        "chart_code": config.chart_code,
        "chart_name": config.chart_name,
        "chart_type": config.chart_type,
        "data_view_code": config.data_view_code,
        "description": config.description,
        "default_time_range": config.default_time_range,
        "refresh_interval": config.refresh_interval,
        "is_active": config.is_active,
        "created_at": config.created_at.isoformat() if config.created_at else None,
        "updated_at": config.updated_at.isoformat() if config.updated_at else None,
    }
