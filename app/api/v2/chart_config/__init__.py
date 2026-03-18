# -*- coding: utf-8 -*-
"""
图表配置 API 模块

提供图表配置的 CRUD 和数据查询接口

Validates: Requirements 7.1, 7.2, 7.3, 7.4, 7.5
"""

from fastapi import APIRouter

# 创建图表配置路由器
chart_config_router = APIRouter(prefix="/chart-configs", tags=["图表配置"])

# 导入子路由
from .views import router as views_router

# 注册子路由
chart_config_router.include_router(views_router, prefix="")

__all__ = ["chart_config_router"]
