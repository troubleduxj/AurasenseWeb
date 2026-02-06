# -*- coding: utf-8 -*-
"""
数据视图 API 请求/响应模型
"""

from typing import List, Optional, Dict, Any
from pydantic import BaseModel, Field
from datetime import datetime


# ==================== 字段映射相关 ====================

class FieldMappingBase(BaseModel):
    """字段映射基础模型"""
    field_name: str = Field(..., description="字段名称（英文标识）", max_length=100)
    field_alias: Optional[str] = Field(None, description="字段别名（中文显示名）", max_length=100)
    field_type: Optional[str] = Field(None, description="字段类型: int/float/string/boolean/timestamp/json", max_length=50)
    data_source: str = Field(..., description="数据源类型: tdengine/postgresql/computed", max_length=20)
    source_table: Optional[str] = Field(None, description="源表名/超级表名", max_length=100)
    source_field: Optional[str] = Field(None, description="源字段名", max_length=100)
    join_condition: Optional[str] = Field(None, description="关联条件，如: device_code = :device_code")
    compute_expression: Optional[str] = Field(None, description="计算表达式，如: field_a + field_b")
    compute_dependencies: Optional[List[str]] = Field(None, description="依赖字段列表")
    aggregation_type: Optional[str] = Field(None, description="聚合类型: sum/avg/max/min/count/last/first", max_length=20)
    aggregation_scope: Optional[str] = Field(None, description="聚合范围: children/all", max_length=20)
    display_config: Optional[Dict[str, Any]] = Field(None, description="显示配置: {icon, color, format, unit}")
    sort_order: int = Field(0, description="排序顺序")
    is_active: bool = Field(True, description="是否激活")


class FieldMappingCreate(FieldMappingBase):
    """创建字段映射请求"""
    pass


class FieldMappingUpdate(BaseModel):
    """更新字段映射请求"""
    field_name: Optional[str] = Field(None, max_length=100)
    field_alias: Optional[str] = Field(None, max_length=100)
    field_type: Optional[str] = Field(None, max_length=50)
    data_source: Optional[str] = Field(None, max_length=20)
    source_table: Optional[str] = Field(None, max_length=100)
    source_field: Optional[str] = Field(None, max_length=100)
    join_condition: Optional[str] = None
    compute_expression: Optional[str] = None
    compute_dependencies: Optional[List[str]] = None
    aggregation_type: Optional[str] = Field(None, max_length=20)
    aggregation_scope: Optional[str] = Field(None, max_length=20)
    display_config: Optional[Dict[str, Any]] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class FieldMappingResponse(FieldMappingBase):
    """字段映射响应"""
    id: int
    data_view_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== 组件绑定相关 ====================

class ComponentFieldMapping(BaseModel):
    """组件字段映射"""
    component_prop: str = Field(..., description="组件属性名")
    view_field: str = Field(..., description="视图字段名")


class ComponentBinding(BaseModel):
    """组件绑定配置"""
    component_code: str = Field(..., description="组件编码")
    is_default: bool = Field(False, description="是否为默认组件")
    field_mappings: List[ComponentFieldMapping] = Field(default_factory=list, description="字段映射列表")


# ==================== 数据视图相关 ====================

class DataViewBase(BaseModel):
    """数据视图基础模型"""
    view_name: str = Field(..., description="视图名称", max_length=100)
    view_code: str = Field(..., description="视图编码（唯一标识）", max_length=50)
    description: Optional[str] = Field(None, description="视图描述")
    device_type_code: Optional[str] = Field(None, description="关联设备分类编码", max_length=50)
    view_type: str = Field("simple", description="视图类型: simple/composite/computed", max_length=20)
    cache_enabled: bool = Field(False, description="是否启用缓存")
    cache_ttl: int = Field(60, description="缓存时间(秒)", ge=0, le=86400)
    is_active: bool = Field(True, description="是否激活")


class DataViewCreate(DataViewBase):
    """创建数据视图请求"""
    field_mappings: List[FieldMappingCreate] = Field(default_factory=list, description="字段映射列表")
    component_bindings: List[ComponentBinding] = Field(default_factory=list, description="组件绑定配置")


class DataViewUpdate(BaseModel):
    """更新数据视图请求"""
    view_name: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = None
    device_type_code: Optional[str] = Field(None, max_length=50)
    view_type: Optional[str] = Field(None, max_length=20)
    cache_enabled: Optional[bool] = None
    cache_ttl: Optional[int] = Field(None, ge=0, le=86400)
    is_active: Optional[bool] = None
    field_mappings: Optional[List[FieldMappingCreate]] = Field(None, description="字段映射列表（完整替换）")
    component_bindings: Optional[List[ComponentBinding]] = Field(None, description="组件绑定配置（完整替换）")


class DataViewResponse(DataViewBase):
    """数据视图响应"""
    id: int
    created_at: datetime
    updated_at: datetime
    created_by: Optional[int] = None
    updated_by: Optional[int] = None
    field_mappings: List[FieldMappingResponse] = Field(default_factory=list)
    component_bindings: List[ComponentBinding] = Field(default_factory=list, description="组件绑定配置")

    class Config:
        from_attributes = True


class DataViewListResponse(BaseModel):
    """数据视图列表响应"""
    id: int
    view_name: str
    view_code: str
    description: Optional[str] = None
    device_type_code: Optional[str] = None
    view_type: str
    cache_enabled: bool
    is_active: bool
    field_count: int = Field(0, description="字段数量")
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# ==================== 查询相关 ====================

class DataViewQueryParams(BaseModel):
    """数据视图查询参数"""
    device_code: str = Field(..., description="设备编码")
    params: Optional[Dict[str, Any]] = Field(None, description="额外查询参数")
    use_cache: Optional[bool] = Field(None, description="是否使用缓存（None 表示使用视图配置）")


class DataViewQueryResponse(BaseModel):
    """数据视图查询响应"""
    data: Dict[str, Any] = Field(..., description="查询结果数据")
    from_cache: bool = Field(..., description="是否来自缓存")
    execution_time_ms: int = Field(..., description="执行时间（毫秒）")
    query_details: Optional[List[Dict[str, Any]]] = Field(None, description="查询详情")
    view_info: Dict[str, Any] = Field(..., description="视图信息")


class BatchQueryParams(BaseModel):
    """批量查询参数"""
    device_codes: List[str] = Field(..., description="设备编码列表", min_items=1, max_items=100)
    params: Optional[Dict[str, Any]] = Field(None, description="额外查询参数")
    use_cache: Optional[bool] = Field(None, description="是否使用缓存")


class BatchQueryResponse(BaseModel):
    """批量查询响应"""
    results: Dict[str, Dict[str, Any]] = Field(..., description="设备编码到查询结果的映射")
    total_devices: int = Field(..., description="查询设备总数")
    success_count: int = Field(..., description="成功数量")
    failed_count: int = Field(..., description="失败数量")
    execution_time_ms: int = Field(..., description="总执行时间（毫秒）")
