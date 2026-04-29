# -*- coding: utf-8 -*-
"""
数据视图查询 API

提供数据视图的查询接口
支持时间范围查询和时间维度聚合（增强功能）
"""

import time
from typing import Optional, Dict, Any, Literal
from datetime import datetime
from fastapi import APIRouter, Depends, Request, Query, Path, Body

from app.models.admin import User
from app.core.dependency import DependAuth, DependAuthPermission
from app.core.response_formatter_v2 import create_formatter
from app.services.data_view import data_view_query_engine
from app.log import logger

from .schemas import (
    DataViewQueryParams,
    DataViewQueryResponse,
    BatchQueryParams,
    BatchQueryResponse
)

router = APIRouter()


@router.get("/{view_code}/query", summary="查询数据视图")
async def query_data_view(
    request: Request,
    view_code: str = Path(..., description="视图编码"),
    device_code: str = Query(..., description="设备编码"),
    use_cache: Optional[bool] = Query(None, description="是否使用缓存"),
    # 新增时间查询参数 - Validates: Requirements 10.2, 10.3, 10.4
    time_range: Optional[Literal["1m", "5m", "15m", "1h", "6h", "24h", "7d", "30d"]] = Query(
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
    interval: Optional[Literal["1m", "5m", "15m", "1h", "6h", "1d"]] = Query(
        None, 
        description="时间聚合间隔: 1m/5m/15m/1h/6h/1d"
    ),
    fill_method: Optional[Literal["null", "previous", "linear", "zero"]] = Query(
        "null", 
        description="数据填充策略: null/previous/linear/zero"
    ),
    current_user: User = DependAuth
):
    """
    查询数据视图
    
    **功能说明**:
    - 根据视图定义查询跨数据源数据
    - 自动合并 TDengine 和 PostgreSQL 数据
    - 执行计算字段
    - 支持缓存
    - 支持时间范围查询和时间维度聚合（增强功能）
    
    **时间参数说明**:
    - time_range: 时间范围快捷方式，如 "1h" 表示最近1小时
    - start_time/end_time: 精确时间范围（ISO 8601 格式）
    - interval: 时间聚合间隔，如 "1h" 表示按小时聚合
    - fill_method: 数据填充策略，用于填充缺失的时间桶
    
    **返回示例（无时间参数 - 向后兼容）**:
    ```json
    {
      "code": 200,
      "data": {
        "data": {
          "temperature": 25.5,
          "humidity": 60.2,
          "device_name": "焊接机器人-001",
          "health_score": 95
        },
        "from_cache": false,
        "execution_time_ms": 45,
        "view_info": {
          "view_code": "welding_station_view",
          "view_name": "焊接工作站综合视图",
          "view_type": "composite"
        }
      }
    }
    ```
    
    **返回示例（有时间参数 - 时间序列格式）**:
    ```json
    {
      "code": 200,
      "data": {
        "time_series": [
          {"time": "2026-02-10T00:00:00", "temperature": 25.5, "humidity": 60},
          {"time": "2026-02-10T01:00:00", "temperature": 26.0, "humidity": 58}
        ],
        "from_cache": false,
        "execution_time_ms": 120,
        "view_info": {...}
      }
    }
    ```
    
    **Validates: Requirements 10.2, 10.3, 10.4**
    """
    formatter = create_formatter(request)
    
    try:
        # 判断是否为时间序列查询
        has_time_params = (
            time_range is not None or 
            (start_time is not None and end_time is not None)
        )
        
        logger.info(
            f"[DataViewAPI] 查询视图: view={view_code}, device={device_code}, "
            f"time_series={has_time_params}"
        )
        
        result = await data_view_query_engine.query(
            view_code=view_code,
            device_code=device_code,
            use_cache=use_cache,
            # 传递时间参数
            time_range=time_range,
            start_time=start_time,
            end_time=end_time,
            interval=interval,
            fill_method=fill_method
        )
        
        return formatter.success(
            data=result,
            message="查询成功"
        )
        
    except ValueError as e:
        logger.warning(f"[DataViewAPI] 查询参数错误: {e}")
        return formatter.error(
            message=str(e),
            code=400,
            error_type="ValidationError"
        )
    except Exception as e:
        logger.error(f"[DataViewAPI] 查询异常: {e}", exc_info=True)
        return formatter.internal_error(f"查询数据视图失败: {str(e)}")


@router.post("/{view_code}/query", summary="查询数据视图（POST）")
async def query_data_view_post(
    request: Request,
    view_code: str = Path(..., description="视图编码"),
    params: DataViewQueryParams = Body(...),
    current_user: User = DependAuth
):
    """
    查询数据视图（POST 方式）
    
    **功能说明**:
    - 支持传递复杂的查询参数
    - 适用于需要额外参数的场景
    - 支持时间范围查询和时间维度聚合（增强功能）
    
    **时间参数说明**:
    - time_range: 时间范围快捷方式，如 "1h" 表示最近1小时
    - start_time/end_time: 精确时间范围（ISO 8601 格式）
    - interval: 时间聚合间隔，如 "1h" 表示按小时聚合
    - fill_method: 数据填充策略，用于填充缺失的时间桶
    
    **请求体示例（无时间参数 - 向后兼容）**:
    ```json
    {
      "device_code": "DEV001",
      "params": {},
      "use_cache": true
    }
    ```
    
    **请求体示例（有时间参数 - 时间序列查询）**:
    ```json
    {
      "device_code": "DEV001",
      "time_range": "24h",
      "interval": "1h",
      "fill_method": "null",
      "use_cache": true
    }
    ```
    
    **返回示例（无时间参数 - 向后兼容）**:
    ```json
    {
      "code": 200,
      "data": {
        "data": {
          "temperature": 25.5,
          "humidity": 60.2
        },
        "from_cache": false,
        "execution_time_ms": 45,
        "view_info": {...}
      }
    }
    ```
    
    **返回示例（有时间参数 - 时间序列格式）**:
    ```json
    {
      "code": 200,
      "data": {
        "time_series": [
          {"time": "2026-02-10T00:00:00", "temperature": 25.5, "humidity": 60},
          {"time": "2026-02-10T01:00:00", "temperature": 26.0, "humidity": 58}
        ],
        "from_cache": false,
        "execution_time_ms": 120,
        "view_info": {...}
      }
    }
    ```
    
    **Validates: Requirements 10.1, 10.3, 10.4**
    """
    formatter = create_formatter(request)
    
    try:
        # 判断是否为时间序列查询
        has_time_params = (
            params.time_range is not None or 
            (params.start_time is not None and params.end_time is not None)
        )
        
        logger.info(
            f"[DataViewAPI] POST查询视图: view={view_code}, device={params.device_code}, "
            f"time_series={has_time_params}"
        )
        
        result = await data_view_query_engine.query(
            view_code=view_code,
            device_code=params.device_code,
            params=params.params,
            use_cache=params.use_cache,
            # 传递时间参数
            time_range=params.time_range,
            start_time=params.start_time,
            end_time=params.end_time,
            interval=params.interval,
            fill_method=params.fill_method
        )
        
        return formatter.success(
            data=result,
            message="查询成功"
        )
        
    except ValueError as e:
        logger.warning(f"[DataViewAPI] 查询参数错误: {e}")
        return formatter.error(
            message=str(e),
            code=400,
            error_type="ValidationError"
        )
    except Exception as e:
        logger.error(f"[DataViewAPI] 查询异常: {e}", exc_info=True)
        return formatter.internal_error(f"查询数据视图失败: {str(e)}")


@router.post("/{view_code}/batch-query", summary="批量查询数据视图")
async def batch_query_data_view(
    request: Request,
    view_code: str = Path(..., description="视图编码"),
    params: BatchQueryParams = Body(...),
    current_user: User = DependAuth
):
    """
    批量查询多个设备的数据视图
    
    **功能说明**:
    - 一次查询多个设备的数据
    - 并行执行，提高效率
    - 返回每个设备的查询结果
    
    **请求体示例**:
    ```json
    {
      "device_codes": ["DEV001", "DEV002", "DEV003"],
      "params": {},
      "use_cache": true
    }
    ```
    
    **返回示例**:
    ```json
    {
      "code": 200,
      "data": {
        "results": {
          "DEV001": {"data": {...}, "from_cache": false},
          "DEV002": {"data": {...}, "from_cache": true},
          "DEV003": {"error": "设备不存在"}
        },
        "total_devices": 3,
        "success_count": 2,
        "failed_count": 1,
        "execution_time_ms": 120
      }
    }
    ```
    """
    formatter = create_formatter(request)
    
    try:
        start_time = time.time()
        
        logger.info(f"[DataViewAPI] 批量查询视图: view={view_code}, devices={len(params.device_codes)}")
        
        results = await data_view_query_engine.batch_query(
            view_code=view_code,
            device_codes=params.device_codes,
            params=params.params,
            use_cache=params.use_cache
        )
        
        # 统计成功/失败数量
        success_count = sum(1 for r in results.values() if 'error' not in r)
        failed_count = len(results) - success_count
        
        execution_time_ms = int((time.time() - start_time) * 1000)
        
        return formatter.success(
            data={
                "results": results,
                "total_devices": len(params.device_codes),
                "success_count": success_count,
                "failed_count": failed_count,
                "execution_time_ms": execution_time_ms
            },
            message=f"批量查询完成，成功 {success_count} 个，失败 {failed_count} 个"
        )
        
    except ValueError as e:
        logger.warning(f"[DataViewAPI] 批量查询参数错误: {e}")
        return formatter.error(
            message=str(e),
            code=400,
            error_type="ValidationError"
        )
    except Exception as e:
        logger.error(f"[DataViewAPI] 批量查询异常: {e}", exc_info=True)
        return formatter.internal_error(f"批量查询数据视图失败: {str(e)}")


@router.delete("/{view_code}/cache", summary="清除视图缓存")
async def clear_view_cache(
    request: Request,
    view_code: str = Path(..., description="视图编码"),
    device_code: Optional[str] = Query(None, description="设备编码（不传则清除该视图所有缓存）"),
    current_user: User = DependAuthPermission
):
    """
    清除数据视图缓存
    
    **功能说明**:
    - 清除指定视图的缓存
    - 可以指定设备编码只清除特定设备的缓存
    - 不指定设备编码则清除该视图的所有缓存
    """
    formatter = create_formatter(request)
    
    try:
        logger.info(f"[DataViewAPI] 清除缓存: view={view_code}, device={device_code}")
        
        await data_view_query_engine.invalidate_cache(view_code, device_code)
        
        return formatter.success(
            data={
                "view_code": view_code,
                "device_code": device_code,
                "cleared": True
            },
            message="缓存清除成功"
        )
        
    except Exception as e:
        logger.error(f"[DataViewAPI] 清除缓存异常: {e}", exc_info=True)
        return formatter.internal_error(f"清除缓存失败: {str(e)}")


@router.get("/{view_code}/cache/stats", summary="获取视图缓存统计")
async def get_cache_stats(
    request: Request,
    view_code: str = Path(..., description="视图编码"),
    current_user: User = DependAuthPermission
):
    """
    获取数据视图缓存统计信息
    
    **功能说明**:
    - 查看缓存命中情况
    - 监控缓存使用状态
    """
    formatter = create_formatter(request)
    
    try:
        stats = data_view_query_engine._cache.get_stats()
        
        return formatter.success(
            data={
                "view_code": view_code,
                "cache_stats": stats
            },
            message="获取缓存统计成功"
        )
        
    except Exception as e:
        logger.error(f"[DataViewAPI] 获取缓存统计异常: {e}", exc_info=True)
        return formatter.internal_error(f"获取缓存统计失败: {str(e)}")
