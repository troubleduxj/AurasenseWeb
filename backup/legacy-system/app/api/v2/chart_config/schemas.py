# -*- coding: utf-8 -*-
"""
图表配置 API 请求/响应模型

包含图表配置的 CRUD 操作相关的请求/响应模型。
支持多种图表类型配置和 JSON 字段验证。

Validates: Requirements 7.6
"""

from typing import List, Optional, Dict, Any, Literal, Union
from pydantic import BaseModel, Field, validator
from datetime import datetime


# ==================== 类型定义 ====================

# 图表类型
ChartType = Literal["line", "bar", "pie", "gauge", "scatter", "heatmap"]

# 时间范围快捷方式（与 time_query 保持一致）
TimeRangeShortcut = Literal["1m", "5m", "15m", "1h", "6h", "24h", "7d", "30d"]

# 时间聚合间隔（与 time_query 保持一致）
TimeInterval = Literal["1m", "5m", "15m", "1h", "6h", "1d"]


# ==================== JSON 字段配置模型 ====================

class AxisConfig(BaseModel):
    """
    轴配置模型
    
    用于定义 X 轴或 Y 轴的配置。
    """
    type: Optional[str] = Field(None, description="轴类型: value/category/time")
    field: Optional[str] = Field(None, description="关联字段名")
    name: Optional[str] = Field(None, description="轴名称")
    min: Optional[Union[int, float]] = Field(None, description="最小值")
    max: Optional[Union[int, float]] = Field(None, description="最大值")
    unit: Optional[str] = Field(None, description="单位")
    formatter: Optional[str] = Field(None, description="格式化模板")
    
    class Config:
        extra = "allow"  # 允许额外字段以支持 ECharts 扩展配置


class SeriesConfig(BaseModel):
    """
    系列配置模型
    
    用于定义图表数据系列的配置。
    """
    name: str = Field(..., description="系列名称")
    field: str = Field(..., description="数据字段名")
    type: Optional[str] = Field(None, description="系列类型（可覆盖图表类型）")
    color: Optional[str] = Field(None, description="系列颜色")
    smooth: Optional[bool] = Field(None, description="是否平滑曲线（折线图）")
    lineStyle: Optional[Dict[str, Any]] = Field(None, description="线条样式")
    areaStyle: Optional[Dict[str, Any]] = Field(None, description="区域样式")
    
    class Config:
        extra = "allow"  # 允许额外字段以支持 ECharts 扩展配置


class ThresholdLine(BaseModel):
    """
    阈值线配置模型
    
    用于在图表中显示告警阈值参考线。
    
    Validates: Requirements 4.1, 4.2
    """
    name: str = Field(..., description="阈值线名称")
    value: Union[int, float] = Field(..., description="阈值数值")
    color: Optional[str] = Field("#ee6666", description="线条颜色")
    lineStyle: Optional[Dict[str, Any]] = Field(
        default_factory=lambda: {"type": "dashed"},
        description="线条样式"
    )
    
    class Config:
        extra = "allow"


class LegendConfig(BaseModel):
    """图例配置模型"""
    show: Optional[bool] = Field(True, description="是否显示图例")
    orient: Optional[str] = Field(None, description="布局方向: horizontal/vertical")
    left: Optional[Union[str, int]] = Field(None, description="左侧位置")
    top: Optional[Union[str, int]] = Field(None, description="顶部位置")
    
    class Config:
        extra = "allow"


class TooltipConfig(BaseModel):
    """提示框配置模型"""
    show: Optional[bool] = Field(True, description="是否显示提示框")
    trigger: Optional[str] = Field("axis", description="触发类型: item/axis/none")
    formatter: Optional[str] = Field(None, description="格式化模板")
    
    class Config:
        extra = "allow"


# ==================== 图表配置基础模型 ====================

class ChartConfigBase(BaseModel):
    """
    图表配置基础模型
    
    包含图表配置的所有可配置字段。
    """
    chart_name: str = Field(..., description="图表名称", max_length=100)
    chart_type: ChartType = Field(..., description="图表类型")
    data_view_code: str = Field(..., description="关联数据视图编码", max_length=50)
    description: Optional[str] = Field(None, description="图表描述")
    
    # 轴配置
    x_axis_config: Optional[Dict[str, Any]] = Field(
        None, 
        description="X轴配置: {type, field, name, formatter}"
    )
    y_axis_config: Optional[Dict[str, Any]] = Field(
        None, 
        description="Y轴配置: {type, name, min, max, unit}"
    )
    
    # 系列配置
    series_config: Optional[List[Dict[str, Any]]] = Field(
        None, 
        description="系列配置: [{name, field, type, color, smooth, lineStyle}]"
    )
    
    # 图例和提示框
    legend_config: Optional[Dict[str, Any]] = Field(None, description="图例配置")
    tooltip_config: Optional[Dict[str, Any]] = Field(None, description="提示框配置")
    
    # 阈值线
    threshold_lines: Optional[List[Dict[str, Any]]] = Field(
        None, 
        description="阈值线配置: [{name, value, color, lineStyle}]"
    )
    
    # 数据配置
    default_time_range: Optional[TimeRangeShortcut] = Field(
        None, 
        description="默认时间范围"
    )
    default_interval: Optional[TimeInterval] = Field(
        None, 
        description="默认聚合间隔"
    )
    refresh_interval: int = Field(
        0, 
        ge=0,
        description="刷新间隔(秒)，0表示不自动刷新"
    )
    
    # 状态
    is_active: bool = Field(True, description="是否激活")
    
    @validator('x_axis_config', 'y_axis_config', pre=True)
    def validate_axis_config(cls, v):
        """验证轴配置 JSON 结构"""
        if v is not None and not isinstance(v, dict):
            raise ValueError('轴配置必须是 JSON 对象')
        return v
    
    @validator('series_config', pre=True)
    def validate_series_config(cls, v):
        """验证系列配置 JSON 结构"""
        if v is not None:
            if not isinstance(v, list):
                raise ValueError('系列配置必须是 JSON 数组')
            for i, item in enumerate(v):
                if not isinstance(item, dict):
                    raise ValueError(f'系列配置第 {i+1} 项必须是 JSON 对象')
                if 'name' not in item or 'field' not in item:
                    raise ValueError(f'系列配置第 {i+1} 项必须包含 name 和 field 字段')
        return v
    
    @validator('threshold_lines', pre=True)
    def validate_threshold_lines(cls, v):
        """验证阈值线配置 JSON 结构"""
        if v is not None:
            if not isinstance(v, list):
                raise ValueError('阈值线配置必须是 JSON 数组')
            for i, item in enumerate(v):
                if not isinstance(item, dict):
                    raise ValueError(f'阈值线配置第 {i+1} 项必须是 JSON 对象')
                if 'name' not in item or 'value' not in item:
                    raise ValueError(f'阈值线配置第 {i+1} 项必须包含 name 和 value 字段')
        return v
    
    @validator('legend_config', 'tooltip_config', pre=True)
    def validate_json_config(cls, v):
        """验证 JSON 配置结构"""
        if v is not None and not isinstance(v, dict):
            raise ValueError('配置必须是 JSON 对象')
        return v


# ==================== 创建请求模型 ====================

class ChartConfigCreate(ChartConfigBase):
    """
    创建图表配置请求模型
    
    继承基础模型，添加 chart_code 字段。
    """
    chart_code: str = Field(
        ..., 
        description="图表编码（唯一标识）", 
        max_length=50,
        pattern=r'^[a-zA-Z][a-zA-Z0-9_]*$'
    )
    
    class Config:
        json_schema_extra = {
            "example": {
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
                        "smooth": True,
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
                "is_active": True
            }
        }


# ==================== 更新请求模型 ====================

class ChartConfigUpdate(BaseModel):
    """
    更新图表配置请求模型
    
    所有字段均为可选，支持部分更新。
    """
    chart_name: Optional[str] = Field(None, description="图表名称", max_length=100)
    chart_type: Optional[ChartType] = Field(None, description="图表类型")
    data_view_code: Optional[str] = Field(None, description="关联数据视图编码", max_length=50)
    description: Optional[str] = Field(None, description="图表描述")
    
    # 轴配置
    x_axis_config: Optional[Dict[str, Any]] = Field(None, description="X轴配置")
    y_axis_config: Optional[Dict[str, Any]] = Field(None, description="Y轴配置")
    
    # 系列配置
    series_config: Optional[List[Dict[str, Any]]] = Field(None, description="系列配置")
    
    # 图例和提示框
    legend_config: Optional[Dict[str, Any]] = Field(None, description="图例配置")
    tooltip_config: Optional[Dict[str, Any]] = Field(None, description="提示框配置")
    
    # 阈值线
    threshold_lines: Optional[List[Dict[str, Any]]] = Field(None, description="阈值线配置")
    
    # 数据配置
    default_time_range: Optional[str] = Field(None, description="默认时间范围")
    default_interval: Optional[str] = Field(None, description="默认聚合间隔")
    refresh_interval: Optional[int] = Field(None, ge=0, description="刷新间隔(秒)")
    
    # 状态
    is_active: Optional[bool] = Field(None, description="是否激活")
    
    @validator('x_axis_config', 'y_axis_config', 'legend_config', 'tooltip_config', pre=True)
    def validate_json_object(cls, v):
        """验证 JSON 对象配置"""
        if v is not None and not isinstance(v, dict):
            raise ValueError('配置必须是 JSON 对象')
        return v
    
    @validator('series_config', 'threshold_lines', pre=True)
    def validate_json_array(cls, v):
        """验证 JSON 数组配置"""
        if v is not None and not isinstance(v, list):
            raise ValueError('配置必须是 JSON 数组')
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "chart_name": "更新后的图表名称",
                "refresh_interval": 60,
                "is_active": True
            }
        }


# ==================== 响应模型 ====================

class ChartConfigResponse(ChartConfigBase):
    """
    图表配置响应模型
    
    包含完整的图表配置信息，包括数据库生成的字段。
    """
    id: int = Field(..., description="主键ID")
    chart_code: str = Field(..., description="图表编码")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    created_by: Optional[int] = Field(None, description="创建人ID")
    updated_by: Optional[int] = Field(None, description="更新人ID")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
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
                        "smooth": True,
                        "color": "#5470c6"
                    }
                ],
                "threshold_lines": [
                    {
                        "name": "高温告警",
                        "value": 80,
                        "color": "#ee6666"
                    }
                ],
                "default_time_range": "24h",
                "default_interval": "1h",
                "refresh_interval": 30,
                "is_active": True,
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00",
                "created_by": 1,
                "updated_by": 1
            }
        }


class ChartConfigListResponse(BaseModel):
    """
    图表配置列表项响应模型
    
    用于列表查询，包含简化的字段。
    """
    id: int = Field(..., description="主键ID")
    chart_code: str = Field(..., description="图表编码")
    chart_name: str = Field(..., description="图表名称")
    chart_type: ChartType = Field(..., description="图表类型")
    data_view_code: str = Field(..., description="关联数据视图编码")
    description: Optional[str] = Field(None, description="图表描述")
    default_time_range: Optional[str] = Field(None, description="默认时间范围")
    refresh_interval: int = Field(0, description="刷新间隔(秒)")
    is_active: bool = Field(True, description="是否激活")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    
    class Config:
        from_attributes = True


# ==================== 图表数据响应模型 ====================

class ChartDataResponse(BaseModel):
    """
    图表数据查询响应模型
    
    包含图表配置和数据点，用于前端渲染图表。
    
    Validates: Requirements 8.2, 8.5
    """
    chart_config: ChartConfigResponse = Field(..., description="图表配置")
    data: List[Dict[str, Any]] = Field(
        default_factory=list, 
        description="数据点数组"
    )
    threshold_lines: Optional[List[Dict[str, Any]]] = Field(
        None, 
        description="阈值线配置"
    )
    from_cache: bool = Field(False, description="是否来自缓存")
    execution_time_ms: Optional[int] = Field(None, description="执行时间（毫秒）")
    
    class Config:
        json_schema_extra = {
            "example": {
                "chart_config": {
                    "id": 1,
                    "chart_code": "welding_temp_trend",
                    "chart_name": "焊接温度趋势图",
                    "chart_type": "line",
                    "data_view_code": "welding_station_view"
                },
                "data": [
                    {"time": "2024-01-15T00:00:00", "temperature": 25.5},
                    {"time": "2024-01-15T01:00:00", "temperature": 26.0}
                ],
                "threshold_lines": [
                    {"name": "高温告警", "value": 80, "color": "#ee6666"}
                ],
                "from_cache": False,
                "execution_time_ms": 120
            }
        }


# ==================== 分页响应模型 ====================

class PaginatedChartConfigResponse(BaseModel):
    """
    分页图表配置响应模型
    """
    items: List[ChartConfigListResponse] = Field(..., description="图表配置列表")
    total: int = Field(..., description="总数量")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    pages: int = Field(..., description="总页数")
    
    class Config:
        json_schema_extra = {
            "example": {
                "items": [],
                "total": 100,
                "page": 1,
                "page_size": 20,
                "pages": 5
            }
        }


# ==================== 导出列表 ====================

__all__ = [
    # 类型定义
    "ChartType",
    "TimeRangeShortcut",
    "TimeInterval",
    # JSON 配置模型
    "AxisConfig",
    "SeriesConfig",
    "ThresholdLine",
    "LegendConfig",
    "TooltipConfig",
    # 图表配置模型
    "ChartConfigBase",
    "ChartConfigCreate",
    "ChartConfigUpdate",
    "ChartConfigResponse",
    "ChartConfigListResponse",
    # 数据响应模型
    "ChartDataResponse",
    "PaginatedChartConfigResponse",
]
