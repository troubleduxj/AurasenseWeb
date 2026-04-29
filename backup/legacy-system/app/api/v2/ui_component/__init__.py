# -*- coding: utf-8 -*-
"""
UI 组件 API 模块

提供 UI 组件注册表的查询接口

Validates: Requirements 9.1, 9.2, 9.3, 9.4
"""

from fastapi import APIRouter

# 创建 UI 组件路由器
ui_component_router = APIRouter(prefix="/ui-components", tags=["UI组件"])

# 导入子路由
from .views import router as views_router

# 注册子路由
ui_component_router.include_router(views_router, prefix="")

__all__ = ["ui_component_router"]
