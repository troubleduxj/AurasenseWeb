# -*- coding: utf-8 -*-
"""
UI 组件 API 请求/响应模型

包含 UI 组件注册表的查询相关的请求/响应模型。
支持多种组件类型的查询和属性绑定信息返回。

Validates: Requirements 9.4
"""

from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field
from datetime import datetime


# ==================== 类型定义 ====================

# 组件类型
ComponentType = Literal["card", "chart", "table", "gauge", "indicator"]


# ==================== 可绑定属性模型 ====================

class BindableProp(BaseModel):
    """
    可绑定属性模型
    
    定义组件可以绑定的数据属性。
    """
    prop_name: str = Field(..., description="属性名称")
    prop_type: str = Field(..., description="属性类型: number/string/array/object/boolean")
    description: Optional[str] = Field(None, description="属性描述")
    required: bool = Field(False, description="是否必需")
    
    class Config:
        json_schema_extra = {
            "example": {
                "prop_name": "value",
                "prop_type": "number",
                "description": "显示的数值",
                "required": True
            }
        }


# ==================== 响应模型 ====================

class UIComponentResponse(BaseModel):
    """
    UI 组件详情响应模型
    
    包含完整的 UI 组件信息，用于获取组件详情。
    
    Validates: Requirements 9.4
    """
    id: int = Field(..., description="主键ID")
    component_code: str = Field(..., description="组件编码（唯一标识）")
    component_name: str = Field(..., description="组件名称")
    component_type: ComponentType = Field(..., description="组件类型")
    description: Optional[str] = Field(None, description="组件描述")
    default_config: Optional[Dict[str, Any]] = Field(
        None, 
        description="默认配置"
    )
    bindable_props: Optional[List[Dict[str, Any]]] = Field(
        None, 
        description="可绑定属性: [{prop_name, prop_type, description, required}]"
    )
    preview_image: Optional[str] = Field(None, description="预览图URL")
    is_active: bool = Field(True, description="是否激活")
    is_builtin: bool = Field(False, description="是否内置组件")
    created_at: datetime = Field(..., description="创建时间")
    updated_at: datetime = Field(..., description="更新时间")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "component_code": "value_card",
                "component_name": "数值卡片",
                "component_type": "card",
                "description": "用于显示单个数值的卡片组件",
                "default_config": {
                    "showIcon": True,
                    "showTrend": False
                },
                "bindable_props": [
                    {"prop_name": "value", "prop_type": "number", "required": True},
                    {"prop_name": "unit", "prop_type": "string", "required": False},
                    {"prop_name": "icon", "prop_type": "string", "required": False},
                    {"prop_name": "color", "prop_type": "string", "required": False},
                    {"prop_name": "trend", "prop_type": "string", "required": False}
                ],
                "preview_image": "/images/components/value_card.png",
                "is_active": True,
                "is_builtin": True,
                "created_at": "2024-01-15T10:30:00",
                "updated_at": "2024-01-15T10:30:00"
            }
        }


class UIComponentListResponse(BaseModel):
    """
    UI 组件列表项响应模型
    
    用于列表查询，包含简化的字段。
    
    Validates: Requirements 9.4
    """
    id: int = Field(..., description="主键ID")
    component_code: str = Field(..., description="组件编码（唯一标识）")
    component_name: str = Field(..., description="组件名称")
    component_type: ComponentType = Field(..., description="组件类型")
    description: Optional[str] = Field(None, description="组件描述")
    is_active: bool = Field(True, description="是否激活")
    is_builtin: bool = Field(False, description="是否内置组件")
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": 1,
                "component_code": "value_card",
                "component_name": "数值卡片",
                "component_type": "card",
                "description": "用于显示单个数值的卡片组件",
                "is_active": True,
                "is_builtin": True
            }
        }


# ==================== 分页响应模型 ====================

class PaginatedUIComponentResponse(BaseModel):
    """
    分页 UI 组件响应模型
    """
    items: List[UIComponentListResponse] = Field(..., description="UI组件列表")
    total: int = Field(..., description="总数量")
    page: int = Field(..., description="当前页码")
    page_size: int = Field(..., description="每页数量")
    pages: int = Field(..., description="总页数")
    
    class Config:
        json_schema_extra = {
            "example": {
                "items": [
                    {
                        "id": 1,
                        "component_code": "value_card",
                        "component_name": "数值卡片",
                        "component_type": "card",
                        "description": "用于显示单个数值的卡片组件",
                        "is_active": True,
                        "is_builtin": True
                    }
                ],
                "total": 8,
                "page": 1,
                "page_size": 20,
                "pages": 1
            }
        }


# ==================== 导出列表 ====================

__all__ = [
    # 类型定义
    "ComponentType",
    # 属性模型
    "BindableProp",
    # 响应模型
    "UIComponentResponse",
    "UIComponentListResponse",
    "PaginatedUIComponentResponse",
]
