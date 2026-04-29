#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""系统健康检查API"""

from datetime import datetime
from fastapi import APIRouter
from app.core.response_formatter_v2 import create_formatter

router = APIRouter(prefix="/system", tags=["系统健康 v2"])


@router.get("/health")
async def get_system_health():
    """获取系统健康状态"""
    formatter = create_formatter()
    
    return formatter.success(
        data={
            "status": "healthy",
            "timestamp": datetime.now().isoformat(),
        },
        message="系统运行正常"
    )
