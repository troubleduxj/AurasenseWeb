# -*- coding: utf-8 -*-
"""
数据视图查询引擎

核心功能：
- 解析视图定义
- 按数据源分组字段
- 并行查询各数据源（TDengine / PostgreSQL）
- 合并结果
- 执行计算字段
- 缓存管理
- 时间范围查询和时间维度聚合（增强功能）
"""

import asyncio
import time
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime

from app.models.data_view import DataView, ViewFieldMapping
from app.core.tdengine_connector import TDengineConnector
from app.core.database import get_database
from app.settings.config import settings
from app.log import logger
from .cache import DataViewCache, data_view_cache
from app.schemas.time_query import TimeQueryParams


class QueryResult:
    """查询结果封装"""
    
    def __init__(
        self,
        data: Dict[str, Any],
        source: str,
        execution_time_ms: int,
        error: Optional[str] = None
    ):
        self.data = data
        self.source = source
        self.execution_time_ms = execution_time_ms
        self.error = error
        self.success = error is None


class DataViewQueryEngine:
    """数据视图查询引擎"""
    
    def __init__(self, cache: Optional[DataViewCache] = None):
        """
        初始化查询引擎
        
        Args:
            cache: 缓存管理器，默认使用全局缓存
        """
        self._cache = cache or data_view_cache
        self._tdengine_connector: Optional[TDengineConnector] = None
    
    async def _get_tdengine_connector(self) -> TDengineConnector:
        """获取 TDengine 连接器"""
        if not self._tdengine_connector:
            self._tdengine_connector = TDengineConnector()
        return self._tdengine_connector
    
    async def query(
        self,
        view_code: str,
        device_code: str,
        params: Optional[Dict[str, Any]] = None,
        use_cache: Optional[bool] = None,
        timeout: float = 30.0,
        # 新增时间参数
        time_range: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        interval: Optional[str] = None,
        fill_method: Optional[str] = "null"
    ) -> Dict[str, Any]:
        """
        统一查询接口（增强版）
        
        Args:
            view_code: 视图编码
            device_code: 设备编码
            params: 额外查询参数
            use_cache: 是否使用缓存（None 表示使用视图配置）
            timeout: 查询超时时间（秒）
            time_range: 时间范围快捷方式 (1m/5m/15m/1h/6h/24h/7d/30d)
            start_time: 开始时间（ISO 8601 格式）
            end_time: 结束时间（ISO 8601 格式）
            interval: 时间聚合间隔 (1m/5m/15m/1h/6h/1d)
            fill_method: 数据填充策略 (null/previous/linear/zero)
            
        Returns:
            合并后的查询结果
            
            当指定时间参数时，返回格式:
            {
                "time_series": [
                    {"time": "2026-02-10T00:00:00", "temperature": 25.5, "humidity": 60},
                    {"time": "2026-02-10T01:00:00", "temperature": 26.0, "humidity": 58},
                    ...
                ],
                "from_cache": false,
                "execution_time_ms": 120,
                "view_info": {...}
            }
            
            无时间参数时，返回原有格式（向后兼容）:
            {
                "data": {...},
                "from_cache": false,
                "execution_time_ms": 120,
                "view_info": {...}
            }
            
        Validates: Requirements 1.1, 1.2, 1.3, 1.4, 1.5
        """
        query_start_time = time.time()
        params = params or {}
        
        # 解析和验证时间参数
        time_params = self._parse_time_params(
            time_range=time_range,
            start_time=start_time,
            end_time=end_time,
            interval=interval,
            fill_method=fill_method
        )
        
        # 判断是否为时间序列查询
        is_time_series_query = time_params.has_time_params()
        
        logger.info(
            f"[DataViewQuery] 开始查询: view={view_code}, device={device_code}, "
            f"time_series={is_time_series_query}"
        )
        
        # 1. 获取视图定义
        view = await self._get_view(view_code)
        if not view:
            raise ValueError(f"视图不存在: {view_code}")
        
        if not view.is_active:
            raise ValueError(f"视图未激活: {view_code}")
        
        # 2. 检查缓存
        should_use_cache = use_cache if use_cache is not None else view.cache_enabled
        
        # 预先获取字段映射（缓存命中时也需要）
        field_mappings = await view.field_mappings.filter(is_active=True).order_by('sort_order').all()
        
        # 构建字段映射信息
        field_mappings_info = []
        for mapping in field_mappings:
            field_mappings_info.append({
                'field_name': mapping.field_name,
                'field_alias': mapping.field_alias,
                'field_type': mapping.field_type,
                'display_config': mapping.display_config,
                'sort_order': mapping.sort_order
            })
        
        # 构建缓存键参数（包含时间参数）
        cache_params = {**params}
        if is_time_series_query:
            resolved_start, resolved_end = time_params.resolve_time_range()
            cache_params['_time_start'] = resolved_start.isoformat() if resolved_start else None
            cache_params['_time_end'] = resolved_end.isoformat() if resolved_end else None
            cache_params['_interval'] = time_params.interval
            cache_params['_fill_method'] = time_params.fill_method
        
        if should_use_cache:
            cached_data = await self._cache.get(view_code, device_code, cache_params)
            if cached_data is not None:
                execution_time_ms = int((time.time() - query_start_time) * 1000)
                logger.info(f"[DataViewQuery] 缓存命中: {view_code}, 耗时 {execution_time_ms}ms")
                
                # 根据查询类型返回不同格式
                if is_time_series_query:
                    return {
                        'time_series': cached_data,
                        'from_cache': True,
                        'execution_time_ms': execution_time_ms,
                        'view_info': {
                            'view_code': view.view_code,
                            'view_name': view.view_name,
                            'view_type': view.view_type,
                            'component_bindings': view.component_bindings or [],
                            'field_mappings': field_mappings_info
                        }
                    }
                else:
                    return {
                        'data': cached_data,
                        'from_cache': True,
                        'execution_time_ms': execution_time_ms,
                        'view_info': {
                            'view_code': view.view_code,
                            'view_name': view.view_name,
                            'view_type': view.view_type,
                            'component_bindings': view.component_bindings or [],
                            'field_mappings': field_mappings_info
                        }
                    }
        
        # 3. 按数据源分组字段
        
        tdengine_fields: List[ViewFieldMapping] = []
        postgresql_fields: List[ViewFieldMapping] = []
        computed_fields: List[ViewFieldMapping] = []
        
        for mapping in field_mappings:
            if mapping.data_source == 'tdengine':
                tdengine_fields.append(mapping)
            elif mapping.data_source == 'postgresql':
                postgresql_fields.append(mapping)
            elif mapping.data_source == 'computed':
                computed_fields.append(mapping)
        
        # 4. 构建查询上下文
        context = {
            'device_code': device_code,
            'view_code': view_code,
            **params
        }
        
        # 5. 根据查询类型执行不同的查询逻辑
        if is_time_series_query:
            # 时间序列查询
            return await self._execute_time_series_query(
                view=view,
                tdengine_fields=tdengine_fields,
                postgresql_fields=postgresql_fields,
                computed_fields=computed_fields,
                context=context,
                time_params=time_params,
                timeout=timeout,
                should_use_cache=should_use_cache,
                cache_params=cache_params,
                field_mappings_info=field_mappings_info,
                query_start_time=query_start_time
            )
        
        # 6. 普通查询（原有逻辑）- 并行查询各数据源
        query_tasks = []
        
        async def empty_tdengine_result():
            return QueryResult({}, 'tdengine', 0)
        
        async def empty_postgresql_result():
            return QueryResult({}, 'postgresql', 0)
        
        if tdengine_fields:
            query_tasks.append(
                self._query_tdengine_with_timeout(tdengine_fields, context, timeout)
            )
        else:
            query_tasks.append(empty_tdengine_result())
        
        if postgresql_fields:
            query_tasks.append(
                self._query_postgresql_with_timeout(postgresql_fields, context, timeout)
            )
        else:
            query_tasks.append(empty_postgresql_result())
        
        results = await asyncio.gather(*query_tasks, return_exceptions=True)
        
        # 6. 合并结果
        merged_data: Dict[str, Any] = {}
        query_details = []
        
        for result in results:
            if isinstance(result, Exception):
                logger.error(f"[DataViewQuery] 查询异常: {result}")
                query_details.append({
                    'source': 'unknown',
                    'success': False,
                    'error': str(result)
                })
                continue
            
            if isinstance(result, QueryResult):
                query_details.append({
                    'source': result.source,
                    'success': result.success,
                    'execution_time_ms': result.execution_time_ms,
                    'error': result.error
                })
                
                if result.success:
                    merged_data.update(result.data)
        
        # 7. 执行计算字段
        if computed_fields:
            computed_data = self._compute_fields(merged_data, computed_fields)
            merged_data.update(computed_data)
        
        # 8. 更新缓存
        if should_use_cache and merged_data:
            await self._cache.set(
                view_code, 
                device_code, 
                merged_data, 
                view.cache_ttl,
                cache_params
            )
        
        execution_time_ms = int((time.time() - query_start_time) * 1000)
        
        logger.info(
            f"[DataViewQuery] 查询完成: view={view_code}, "
            f"fields={len(merged_data)}, 耗时 {execution_time_ms}ms"
        )
        
        return {
            'data': merged_data,
            'from_cache': False,
            'execution_time_ms': execution_time_ms,
            'query_details': query_details,
            'view_info': {
                'view_code': view.view_code,
                'view_name': view.view_name,
                'view_type': view.view_type,
                'component_bindings': view.component_bindings or [],
                'field_mappings': field_mappings_info
            }
        }
    
    async def _get_view(self, view_code: str) -> Optional[DataView]:
        """获取视图定义"""
        return await DataView.filter(view_code=view_code).first()
    
    def _parse_time_params(
        self,
        time_range: Optional[str] = None,
        start_time: Optional[datetime] = None,
        end_time: Optional[datetime] = None,
        interval: Optional[str] = None,
        fill_method: Optional[str] = "null"
    ) -> TimeQueryParams:
        """
        解析和验证时间参数
        
        Args:
            time_range: 时间范围快捷方式
            start_time: 开始时间
            end_time: 结束时间
            interval: 聚合间隔
            fill_method: 填充策略
            
        Returns:
            TimeQueryParams: 验证后的时间参数对象
            
        Raises:
            ValueError: 当时间参数无效时
            
        Validates: Requirements 1.1, 1.2, 1.4, 1.5
        """
        try:
            return TimeQueryParams(
                time_range=time_range,
                start_time=start_time,
                end_time=end_time,
                interval=interval,
                fill_method=fill_method or "null"
            )
        except Exception as e:
            logger.error(f"[DataViewQuery] 时间参数验证失败: {e}")
            raise ValueError(f"Invalid time parameters: {e}")
    
    async def _execute_time_series_query(
        self,
        view: DataView,
        tdengine_fields: List[ViewFieldMapping],
        postgresql_fields: List[ViewFieldMapping],
        computed_fields: List[ViewFieldMapping],
        context: Dict[str, Any],
        time_params: TimeQueryParams,
        timeout: float,
        should_use_cache: bool,
        cache_params: Dict[str, Any],
        field_mappings_info: List[Dict[str, Any]],
        query_start_time: float
    ) -> Dict[str, Any]:
        """
        执行时间序列查询
        
        当指定时间参数时，返回 time_series 数组格式
        
        Args:
            view: 数据视图对象
            tdengine_fields: TDengine 字段列表
            postgresql_fields: PostgreSQL 字段列表
            computed_fields: 计算字段列表
            context: 查询上下文
            time_params: 时间参数
            timeout: 超时时间
            should_use_cache: 是否使用缓存
            cache_params: 缓存参数
            field_mappings_info: 字段映射信息
            query_start_time: 查询开始时间
            
        Returns:
            包含 time_series 数组的查询结果
            
        Validates: Requirements 1.1, 1.2, 1.3, 2.1, 2.2, 2.3, 2.4, 2.5
        """
        # 解析时间范围
        resolved_start, resolved_end = time_params.resolve_time_range()
        
        if resolved_start is None or resolved_end is None:
            # 如果没有有效的时间范围，返回空结果
            execution_time_ms = int((time.time() - query_start_time) * 1000)
            return {
                'time_series': [],
                'from_cache': False,
                'execution_time_ms': execution_time_ms,
                'view_info': {
                    'view_code': view.view_code,
                    'view_name': view.view_name,
                    'view_type': view.view_type,
                    'component_bindings': view.component_bindings or [],
                    'field_mappings': field_mappings_info
                }
            }
        
        time_series_data: List[Dict[str, Any]] = []
        query_details = []
        
        # 时间序列查询主要针对 TDengine 数据
        if tdengine_fields:
            try:
                connector = await self._get_tdengine_connector()
                db_name = settings.TDENGINE_DATABASE
                
                # 按源表分组
                table_fields: Dict[str, List[ViewFieldMapping]] = {}
                for f in tdengine_fields:
                    table = f.source_table
                    if table not in table_fields:
                        table_fields[table] = []
                    table_fields[table].append(f)
                
                # 查询每个表的时间序列数据
                for table, field_list in table_fields.items():
                    try:
                        table_time_series = await asyncio.wait_for(
                            self._query_tdengine_time_series(
                                connector=connector,
                                db_name=db_name,
                                table=table,
                                fields=field_list,
                                context=context,
                                start_time=resolved_start,
                                end_time=resolved_end,
                                interval=time_params.interval,
                                fill_method=time_params.fill_method
                            ),
                            timeout=timeout
                        )
                        
                        # 合并时间序列数据
                        if table_time_series:
                            if not time_series_data:
                                time_series_data = table_time_series
                            else:
                                # 按时间戳合并多个表的数据
                                time_series_data = self._merge_time_series(
                                    time_series_data, 
                                    table_time_series
                                )
                        
                        query_details.append({
                            'source': 'tdengine',
                            'table': table,
                            'success': True,
                            'records': len(table_time_series) if table_time_series else 0
                        })
                        
                    except asyncio.TimeoutError:
                        logger.error(f"[DataViewQuery] TDengine 时间序列查询超时: {table}")
                        query_details.append({
                            'source': 'tdengine',
                            'table': table,
                            'success': False,
                            'error': 'Query timeout'
                        })
                    except Exception as e:
                        logger.error(f"[DataViewQuery] TDengine 时间序列查询失败: {table}, {e}")
                        query_details.append({
                            'source': 'tdengine',
                            'table': table,
                            'success': False,
                            'error': str(e)
                        })
                        
            except Exception as e:
                logger.error(f"[DataViewQuery] TDengine 连接失败: {e}")
                query_details.append({
                    'source': 'tdengine',
                    'success': False,
                    'error': str(e)
                })
        
        # 更新缓存
        if should_use_cache and time_series_data:
            await self._cache.set(
                view.view_code,
                context.get('device_code', ''),
                time_series_data,
                view.cache_ttl,
                cache_params
            )
        
        execution_time_ms = int((time.time() - query_start_time) * 1000)
        
        logger.info(
            f"[DataViewQuery] 时间序列查询完成: view={view.view_code}, "
            f"records={len(time_series_data)}, 耗时 {execution_time_ms}ms"
        )
        
        return {
            'time_series': time_series_data,
            'from_cache': False,
            'execution_time_ms': execution_time_ms,
            'query_details': query_details,
            'view_info': {
                'view_code': view.view_code,
                'view_name': view.view_name,
                'view_type': view.view_type,
                'component_bindings': view.component_bindings or [],
                'field_mappings': field_mappings_info
            }
        }
    
    async def _query_tdengine_time_series(
        self,
        connector: TDengineConnector,
        db_name: str,
        table: str,
        fields: List[ViewFieldMapping],
        context: Dict[str, Any],
        start_time: datetime,
        end_time: datetime,
        interval: Optional[str],
        fill_method: Optional[str]
    ) -> List[Dict[str, Any]]:
        """
        查询 TDengine 时间序列数据
        
        生成带 INTERVAL 子句的 TDengine SQL，支持 FILL 策略
        
        Args:
            connector: TDengine 连接器
            db_name: 数据库名称
            table: 表名
            fields: 字段列表
            context: 查询上下文
            start_time: 开始时间
            end_time: 结束时间
            interval: 聚合间隔
            fill_method: 填充策略
            
        Returns:
            时间序列数据数组 [{time, field1, field2, ...}]
            
        Validates: Requirements 2.1, 2.2, 2.3, 2.4, 2.5, 2.6
        """
        result: List[Dict[str, Any]] = []
        device_code = context.get('device_code', '')
        
        # 构建 SELECT 字段列表
        select_parts = []
        field_names = []
        
        for f in fields:
            source_field = f.source_field or f.field_name
            agg_type = f.aggregation_type
            
            if interval:
                # 有聚合间隔时，使用聚合函数
                if agg_type:
                    agg_func_map = {
                        'sum': 'SUM',
                        'avg': 'AVG',
                        'max': 'MAX',
                        'min': 'MIN',
                        'count': 'COUNT',
                        'last': 'LAST',
                        'first': 'FIRST'
                    }
                    agg_func = agg_func_map.get(agg_type.lower(), 'AVG')
                else:
                    # 默认使用 AVG 聚合
                    agg_func = 'AVG'
                select_parts.append(f"{agg_func}({source_field}) as {f.field_name}")
            else:
                # 无聚合间隔时，直接查询原始数据
                select_parts.append(f"{source_field} as {f.field_name}")
            
            field_names.append(f.field_name)
        
        select_clause = ', '.join(select_parts)
        
        # 格式化时间
        start_str = start_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
        end_str = end_time.strftime('%Y-%m-%d %H:%M:%S.%f')[:-3]
        
        # 构建 SQL
        if interval:
            # 带聚合间隔的查询
            interval_clause = self._convert_interval_to_tdengine(interval)
            fill_clause = self._convert_fill_method_to_tdengine(fill_method)
            
            sql = f"""
                SELECT _wstart as time, {select_clause}
                FROM {table}
                WHERE device_code = '{device_code}'
                  AND ts >= '{start_str}'
                  AND ts < '{end_str}'
                INTERVAL({interval_clause})
                {fill_clause}
                ORDER BY _wstart ASC
            """
        else:
            # 原始数据查询
            sql = f"""
                SELECT ts as time, {select_clause}
                FROM {table}
                WHERE device_code = '{device_code}'
                  AND ts >= '{start_str}'
                  AND ts < '{end_str}'
                ORDER BY ts ASC
            """
        
        logger.debug(f"[DataViewQuery] TDengine Time Series SQL: {sql}")
        
        response = await connector.query_data(sql, db_name=db_name)
        
        # 解析响应
        if response and response.get('code') == 0:
            data = response.get('data', [])
            column_meta = response.get('column_meta', [])
            columns = [col[0] for col in column_meta] if column_meta else ['time'] + field_names
            
            for row in data:
                point = {}
                for i, col_name in enumerate(columns):
                    if i < len(row):
                        value = row[i]
                        # 处理时间戳
                        if col_name == 'time' and value is not None:
                            if isinstance(value, datetime):
                                point['time'] = value.isoformat()
                            else:
                                point['time'] = str(value)
                        else:
                            point[col_name] = value
                result.append(point)
        
        return result
    
    def _convert_interval_to_tdengine(self, interval: Optional[str]) -> str:
        """
        将间隔参数转换为 TDengine INTERVAL 格式
        
        Args:
            interval: 间隔参数 (1m/5m/15m/1h/6h/1d)
            
        Returns:
            TDengine INTERVAL 格式字符串
        """
        if not interval:
            return '1h'  # 默认 1 小时
        
        # TDengine 支持的间隔格式: s(秒), m(分), h(时), d(天)
        interval_map = {
            '1m': '1m',
            '5m': '5m',
            '15m': '15m',
            '1h': '1h',
            '6h': '6h',
            '1d': '1d'
        }
        
        return interval_map.get(interval, '1h')
    
    def _convert_fill_method_to_tdengine(self, fill_method: Optional[str]) -> str:
        """
        将填充策略转换为 TDengine FILL 子句
        
        Args:
            fill_method: 填充策略 (null/previous/linear/zero)
            
        Returns:
            TDengine FILL 子句字符串
            
        Validates: Requirements 2.3, 2.4
        """
        if not fill_method or fill_method == 'null':
            return 'FILL(NULL)'
        
        fill_map = {
            'null': 'FILL(NULL)',
            'previous': 'FILL(PREV)',
            'linear': 'FILL(LINEAR)',
            'zero': 'FILL(VALUE, 0)'
        }
        
        return fill_map.get(fill_method, 'FILL(NULL)')
    
    def _merge_time_series(
        self,
        series1: List[Dict[str, Any]],
        series2: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        合并两个时间序列数据
        
        按时间戳合并，相同时间戳的数据点合并字段
        
        Args:
            series1: 第一个时间序列
            series2: 第二个时间序列
            
        Returns:
            合并后的时间序列
        """
        # 创建时间戳到数据点的映射
        time_map: Dict[str, Dict[str, Any]] = {}
        
        for point in series1:
            time_key = point.get('time', '')
            if time_key:
                time_map[time_key] = point.copy()
        
        for point in series2:
            time_key = point.get('time', '')
            if time_key:
                if time_key in time_map:
                    # 合并字段
                    time_map[time_key].update(point)
                else:
                    time_map[time_key] = point.copy()
        
        # 按时间排序返回
        sorted_times = sorted(time_map.keys())
        return [time_map[t] for t in sorted_times]
    
    async def _query_tdengine_with_timeout(
        self,
        fields: List[ViewFieldMapping],
        context: Dict[str, Any],
        timeout: float
    ) -> QueryResult:
        """带超时的 TDengine 查询"""
        try:
            return await asyncio.wait_for(
                self._query_tdengine(fields, context),
                timeout=timeout
            )
        except asyncio.TimeoutError:
            return QueryResult({}, 'tdengine', int(timeout * 1000), 'Query timeout')
        except Exception as e:
            logger.error(f"[DataViewQuery] TDengine 查询失败: {e}")
            return QueryResult({}, 'tdengine', 0, str(e))
    
    async def _query_postgresql_with_timeout(
        self,
        fields: List[ViewFieldMapping],
        context: Dict[str, Any],
        timeout: float
    ) -> QueryResult:
        """带超时的 PostgreSQL 查询"""
        try:
            return await asyncio.wait_for(
                self._query_postgresql(fields, context),
                timeout=timeout
            )
        except asyncio.TimeoutError:
            return QueryResult({}, 'postgresql', int(timeout * 1000), 'Query timeout')
        except Exception as e:
            logger.error(f"[DataViewQuery] PostgreSQL 查询失败: {e}")
            return QueryResult({}, 'postgresql', 0, str(e))
    
    async def _query_tdengine(
        self,
        fields: List[ViewFieldMapping],
        context: Dict[str, Any]
    ) -> QueryResult:
        """
        查询 TDengine 数据
        
        按源表分组查询，支持聚合
        """
        start_time = time.time()
        result: Dict[str, Any] = {}
        
        if not fields:
            return QueryResult(result, 'tdengine', 0)
        
        # 按源表分组
        table_fields: Dict[str, List[ViewFieldMapping]] = {}
        for f in fields:
            table = f.source_table
            if table not in table_fields:
                table_fields[table] = []
            table_fields[table].append(f)
        
        connector = await self._get_tdengine_connector()
        db_name = settings.TDENGINE_DATABASE
        device_code = context.get('device_code', '')
        
        # 查询每个表
        for table, field_list in table_fields.items():
            try:
                # 检查是否有聚合字段
                has_aggregation = any(f.aggregation_type for f in field_list)
                
                if has_aggregation:
                    # 聚合查询
                    table_result = await self._query_tdengine_aggregation(
                        connector, db_name, table, field_list, context
                    )
                else:
                    # 普通查询（获取最新值）
                    table_result = await self._query_tdengine_latest(
                        connector, db_name, table, field_list, context
                    )
                
                result.update(table_result)
                
            except Exception as e:
                logger.error(f"[DataViewQuery] TDengine 表 {table} 查询失败: {e}")
        
        execution_time_ms = int((time.time() - start_time) * 1000)
        return QueryResult(result, 'tdengine', execution_time_ms)
    
    async def _query_tdengine_latest(
        self,
        connector: TDengineConnector,
        db_name: str,
        table: str,
        fields: List[ViewFieldMapping],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """查询 TDengine 最新数据"""
        result = {}
        device_code = context.get('device_code', '')
        
        # 构建 SELECT 字段列表
        select_fields = []
        for f in fields:
            source_field = f.source_field or f.field_name
            select_fields.append(source_field)
        
        # 使用 LAST 函数获取最新值
        last_fields = ', '.join([f"LAST({f})" for f in select_fields])
        
        sql = f"""
            SELECT {last_fields}
            FROM {table}
            WHERE device_code = '{device_code}'
        """
        
        logger.debug(f"[DataViewQuery] TDengine SQL: {sql}")
        
        response = await connector.query_data(sql, db_name=db_name)
        
        # 解析响应
        if response and response.get('code') == 0:
            data = response.get('data', [])
            if data and len(data) > 0:
                row = data[0]
                for i, f in enumerate(fields):
                    if i < len(row):
                        result[f.field_name] = row[i]
        
        return result
    
    async def _query_tdengine_aggregation(
        self,
        connector: TDengineConnector,
        db_name: str,
        table: str,
        fields: List[ViewFieldMapping],
        context: Dict[str, Any]
    ) -> Dict[str, Any]:
        """查询 TDengine 聚合数据"""
        result = {}
        device_code = context.get('device_code', '')
        
        # 构建聚合查询
        select_parts = []
        for f in fields:
            source_field = f.source_field or f.field_name
            agg_type = f.aggregation_type
            
            if agg_type:
                # 映射聚合函数
                agg_func_map = {
                    'sum': 'SUM',
                    'avg': 'AVG',
                    'max': 'MAX',
                    'min': 'MIN',
                    'count': 'COUNT',
                    'last': 'LAST',
                    'first': 'FIRST'
                }
                agg_func = agg_func_map.get(agg_type.lower(), 'LAST')
                select_parts.append(f"{agg_func}({source_field}) as {f.field_name}")
            else:
                select_parts.append(f"LAST({source_field}) as {f.field_name}")
        
        select_clause = ', '.join(select_parts)
        
        # 检查聚合范围
        aggregation_scope = fields[0].aggregation_scope if fields else None
        
        if aggregation_scope == 'children':
            # 聚合子设备数据 - 需要获取子设备列表
            # 这里简化处理，实际需要从设备树获取子设备
            sql = f"""
                SELECT {select_clause}
                FROM {table}
                WHERE device_code LIKE '{device_code}%'
            """
        else:
            sql = f"""
                SELECT {select_clause}
                FROM {table}
                WHERE device_code = '{device_code}'
            """
        
        logger.debug(f"[DataViewQuery] TDengine Aggregation SQL: {sql}")
        
        response = await connector.query_data(sql, db_name=db_name)
        
        # 解析响应
        if response and response.get('code') == 0:
            data = response.get('data', [])
            column_meta = response.get('column_meta', [])
            
            if data and len(data) > 0:
                row = data[0]
                columns = [col[0] for col in column_meta] if column_meta else []
                
                for i, col_name in enumerate(columns):
                    if i < len(row):
                        result[col_name] = row[i]
        
        return result

    async def _query_postgresql(
        self,
        fields: List[ViewFieldMapping],
        context: Dict[str, Any]
    ) -> QueryResult:
        """
        查询 PostgreSQL 数据
        
        支持动态条件替换
        """
        start_time = time.time()
        result: Dict[str, Any] = {}
        
        if not fields:
            return QueryResult(result, 'postgresql', 0)
        
        db_manager = await get_database()
        device_code = context.get('device_code', '')
        
        for f in fields:
            try:
                source_table = f.source_table
                source_field = f.source_field or f.field_name
                join_condition = f.join_condition
                
                if not source_table:
                    continue
                
                # 构建查询条件
                if join_condition:
                    # 替换条件中的参数占位符
                    condition = self._replace_params(join_condition, context)
                else:
                    # 默认使用 device_code 条件
                    condition = f"device_code = '{device_code}'"
                
                # 检查是否有聚合
                agg_type = f.aggregation_type
                if agg_type:
                    agg_func_map = {
                        'sum': 'SUM',
                        'avg': 'AVG',
                        'max': 'MAX',
                        'min': 'MIN',
                        'count': 'COUNT'
                    }
                    agg_func = agg_func_map.get(agg_type.lower())
                    if agg_func:
                        sql = f"""
                            SELECT {agg_func}({source_field}) as value
                            FROM {source_table}
                            WHERE {condition}
                        """
                    else:
                        sql = f"""
                            SELECT {source_field} as value
                            FROM {source_table}
                            WHERE {condition}
                            ORDER BY id DESC
                            LIMIT 1
                        """
                else:
                    sql = f"""
                        SELECT {source_field} as value
                        FROM {source_table}
                        WHERE {condition}
                        ORDER BY id DESC
                        LIMIT 1
                    """
                
                logger.debug(f"[DataViewQuery] PostgreSQL SQL: {sql}")
                
                # 执行查询
                rows = await db_manager.execute_query(sql)
                
                if rows and len(rows) > 0:
                    result[f.field_name] = rows[0]['value']
                    
            except Exception as e:
                logger.error(f"[DataViewQuery] PostgreSQL 字段 {f.field_name} 查询失败: {e}")
        
        execution_time_ms = int((time.time() - start_time) * 1000)
        return QueryResult(result, 'postgresql', execution_time_ms)
    
    def _replace_params(self, template: str, context: Dict[str, Any]) -> str:
        """
        替换模板中的参数占位符
        
        支持格式：
        - :param_name
        - {param_name}
        """
        result = template
        
        for key, value in context.items():
            # 替换 :param_name 格式
            result = result.replace(f':{key}', f"'{value}'" if isinstance(value, str) else str(value))
            # 替换 {param_name} 格式
            result = result.replace(f'{{{key}}}', f"'{value}'" if isinstance(value, str) else str(value))
        
        return result
    
    def _compute_fields(
        self,
        data: Dict[str, Any],
        computed_fields: List[ViewFieldMapping]
    ) -> Dict[str, Any]:
        """
        执行计算字段
        
        使用安全的表达式求值
        """
        result: Dict[str, Any] = {}
        
        for f in computed_fields:
            if not f.compute_expression:
                continue
            
            # 检查依赖字段是否都存在
            deps = f.compute_dependencies or []
            missing_deps = [d for d in deps if d not in data]
            
            if missing_deps:
                logger.warning(
                    f"[DataViewQuery] 计算字段 {f.field_name} 缺少依赖: {missing_deps}"
                )
                result[f.field_name] = None
                continue
            
            try:
                # 创建安全的执行环境
                safe_env = {}
                for name in deps:
                    value = data.get(name)
                    # 确保数值类型
                    if value is not None:
                        try:
                            safe_env[name] = float(value)
                        except (ValueError, TypeError):
                            safe_env[name] = value
                
                # 添加安全的数学函数
                safe_builtins = {
                    'abs': abs,
                    'min': min,
                    'max': max,
                    'round': round,
                    'sum': sum,
                    'len': len,
                    'pow': pow,
                    'int': int,
                    'float': float,
                    'bool': bool,
                }
                
                # 执行表达式
                value = eval(
                    f.compute_expression,
                    {"__builtins__": safe_builtins},
                    safe_env
                )
                
                result[f.field_name] = value
                
            except ZeroDivisionError:
                logger.warning(f"[DataViewQuery] 计算字段 {f.field_name} 除零错误")
                result[f.field_name] = None
            except Exception as e:
                logger.error(f"[DataViewQuery] 计算字段 {f.field_name} 执行失败: {e}")
                result[f.field_name] = None
        
        return result
    
    async def batch_query(
        self,
        view_code: str,
        device_codes: List[str],
        params: Optional[Dict[str, Any]] = None,
        use_cache: Optional[bool] = None,
        max_concurrent: int = 10
    ) -> Dict[str, Dict[str, Any]]:
        """
        批量查询多个设备
        
        Args:
            view_code: 视图编码
            device_codes: 设备编码列表
            params: 额外查询参数
            use_cache: 是否使用缓存
            max_concurrent: 最大并发数
            
        Returns:
            设备编码到查询结果的映射
        """
        results: Dict[str, Dict[str, Any]] = {}
        
        # 使用信号量限制并发
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def query_with_semaphore(device_code: str):
            async with semaphore:
                try:
                    result = await self.query(view_code, device_code, params, use_cache)
                    return device_code, result
                except Exception as e:
                    logger.error(f"[DataViewQuery] 批量查询设备 {device_code} 失败: {e}")
                    return device_code, {'error': str(e)}
        
        tasks = [query_with_semaphore(code) for code in device_codes]
        query_results = await asyncio.gather(*tasks)
        
        for device_code, result in query_results:
            results[device_code] = result
        
        return results
    
    async def invalidate_cache(
        self,
        view_code: str,
        device_code: Optional[str] = None
    ) -> None:
        """
        使缓存失效
        
        Args:
            view_code: 视图编码
            device_code: 设备编码（可选）
        """
        await self._cache.invalidate(view_code, device_code)


# 全局查询引擎实例
data_view_query_engine = DataViewQueryEngine()
