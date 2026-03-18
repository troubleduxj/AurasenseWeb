# -*- coding: utf-8 -*-
"""
数据视图 API 模块

提供数据视图的 CRUD 和查询接口，以及 WebSocket 实时推送端点
"""

from fastapi import APIRouter

# 创建数据视图路由器
data_view_router = APIRouter(prefix="/data-views", tags=["数据视图管理 v2"])

# 导入子路由
from .views import router as views_router
from .query import router as query_router
from .websocket import router as websocket_router

# 注册子路由 - 使用空字符串前缀，因为父路由器已有 /data-views 前缀
# views_router 包含 CRUD 操作，query_router 包含查询操作
# websocket_router 包含 WebSocket 实时推送端点
# 两者的路径不会冲突（views 用 "" 和 "/{view_code}"，query 用 "/{view_code}/query" 等）
data_view_router.include_router(views_router, prefix="")
data_view_router.include_router(query_router, prefix="")
data_view_router.include_router(websocket_router, prefix="")

__all__ = ["data_view_router"]
