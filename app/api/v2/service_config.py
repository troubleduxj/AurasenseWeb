#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统配置管理API
支持读取和修改.env配置文件
"""

import os
import re
from typing import Dict, Optional, List
from pathlib import Path
from pydantic import BaseModel, Field
from fastapi import APIRouter, HTTPException, Depends
from app.core.response_formatter_v2 import create_formatter
from app.log import logger

router = APIRouter(tags=["系统配置管理"])


class ServiceConfig(BaseModel):
    """服务配置模型"""

    # TDengine配置
    tdengine_host: str = Field(default="localhost", description="TDengine主机地址")
    tdengine_port: int = Field(default=6041, description="TDengine端口")
    tdengine_user: str = Field(default="root", description="TDengine用户名")
    tdengine_password: str = Field(default="", description="TDengine密码")
    tdengine_database: str = Field(default="test_db", description="TDengine数据库名")

    # Redis配置
    redis_host: str = Field(default="localhost", description="Redis主机地址")
    redis_port: int = Field(default=6379, description="Redis端口")
    redis_password: Optional[str] = Field(default=None, description="Redis密码")
    redis_db: int = Field(default=0, description="Redis数据库号")

    # Celery Redis配置
    celery_broker_url: Optional[str] = Field(default=None, description="Celery Broker URL")
    celery_result_backend: Optional[str] = Field(default=None, description="Celery Result Backend")


class ServiceConfigResponse(BaseModel):
    """服务配置响应（不包含密码）"""

    tdengine_host: str
    tdengine_port: int
    tdengine_user: str
    tdengine_database: str
    tdengine_password_set: bool  # 是否已设置密码

    redis_host: str
    redis_port: int
    redis_db: int
    redis_password_set: bool

    celery_broker_url: Optional[str]
    celery_result_backend: Optional[str]


class ConfigUpdateRequest(BaseModel):
    """配置更新请求"""

    tdengine_host: Optional[str] = None
    tdengine_port: Optional[int] = None
    tdengine_user: Optional[str] = None
    tdengine_password: Optional[str] = None
    tdengine_database: Optional[str] = None

    redis_host: Optional[str] = None
    redis_port: Optional[int] = None
    redis_password: Optional[str] = None
    redis_db: Optional[int] = None

    celery_broker_url: Optional[str] = None
    celery_result_backend: Optional[str] = None


def get_env_file_path() -> Path:
    """获取当前环境的.env文件路径"""
    env = os.getenv("APP_ENV", "dev")
    base_dir = Path(__file__).parent.parent.parent  # app目录

    if env == "dev":
        env_file = base_dir / ".env.dev"
    else:
        env_file = base_dir / ".env.prod"

    # 如果指定的环境文件不存在，回退到默认的.env文件
    if not env_file.exists():
        env_file = base_dir / ".env"

    return env_file


def parse_env_file(env_file: Path) -> Dict[str, str]:
    """解析.env文件，返回配置字典"""
    config = {}

    if not env_file.exists():
        return config

    with open(env_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            # 跳过注释和空行
            if not line or line.startswith("#") or line.startswith("//"):
                continue

            # 解析KEY=VALUE格式
            if "=" in line:
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                # 去除引号
                if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
                    value = value[1:-1]
                config[key] = value

    return config


def update_env_file(env_file: Path, updates: Dict[str, str]) -> bool:
    """更新.env文件"""
    try:
        # 读取现有内容
        lines = []
        existing_keys = set()

        if env_file.exists():
            with open(env_file, "r", encoding="utf-8") as f:
                lines = f.readlines()

        # 处理每一行，更新存在的key
        updated_lines = []
        for line in lines:
            stripped = line.strip()

            # 保留注释和空行
            if not stripped or stripped.startswith("#") or stripped.startswith("//"):
                updated_lines.append(line)
                continue

            # 检查是否是我们要更新的key
            if "=" in stripped:
                key = stripped.split("=", 1)[0].strip()
                if key in updates:
                    # 保留注释部分
                    comment = ""
                    if "#" in line:
                        comment = line[line.index("#") :]
                    elif "//" in line:
                        comment = line[line.index("//") :]

                    new_value = updates[key]
                    if comment:
                        updated_lines.append(f"{key}={new_value}  {comment}")
                    else:
                        updated_lines.append(f"{key}={new_value}\n")
                    existing_keys.add(key)
                    continue

            updated_lines.append(line)

        # 添加新的配置项（如果不存在）
        for key, value in updates.items():
            if key not in existing_keys:
                updated_lines.append(f"{key}={value}\n")

        # 写回文件
        with open(env_file, "w", encoding="utf-8") as f:
            f.writelines(updated_lines)

        return True

    except Exception as e:
        logger.error(f"更新.env文件失败: {str(e)}")
        return False


@router.get("/service-config", summary="获取服务配置")
async def get_service_config():
    """获取当前服务配置（不包含敏感信息）"""
    try:
        env_file = get_env_file_path()
        config = parse_env_file(env_file)

        # 构建响应（隐藏密码）
        response = ServiceConfigResponse(
            tdengine_host=config.get("TDENGINE_HOST", "localhost"),
            tdengine_port=int(config.get("TDENGINE_PORT", "6041")),
            tdengine_user=config.get("TDENGINE_USER", "root"),
            tdengine_database=config.get("TDENGINE_DATABASE", "test_db"),
            tdengine_password_set=bool(config.get("TDENGINE_PASSWORD")),
            redis_host=config.get("REDIS_HOST", "localhost"),
            redis_port=int(config.get("REDIS_PORT", "6379")),
            redis_db=int(config.get("REDIS_DB", "0")),
            redis_password_set=bool(config.get("REDIS_PASSWORD")),
            celery_broker_url=config.get("CELERY_BROKER_URL"),
            celery_result_backend=config.get("CELERY_RESULT_BACKEND"),
        )

        formatter = create_formatter()
        return formatter.success(data=response.model_dump(), message="获取服务配置成功")

    except Exception as e:
        logger.error(f"获取服务配置失败: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.error(message=f"获取服务配置失败: {str(e)}")


@router.put("/service-config", summary="更新服务配置")
async def update_service_config(request: ConfigUpdateRequest):
    """更新服务配置"""
    try:
        env_file = get_env_file_path()

        # 构建更新字典
        updates = {}

        # TDengine配置
        if request.tdengine_host is not None:
            updates["TDENGINE_HOST"] = request.tdengine_host
        if request.tdengine_port is not None:
            updates["TDENGINE_PORT"] = str(request.tdengine_port)
        if request.tdengine_user is not None:
            updates["TDENGINE_USER"] = request.tdengine_user
        if request.tdengine_password is not None:
            updates["TDENGINE_PASSWORD"] = request.tdengine_password
        if request.tdengine_database is not None:
            updates["TDENGINE_DATABASE"] = request.tdengine_database

        # Redis配置
        if request.redis_host is not None:
            updates["REDIS_HOST"] = request.redis_host
        if request.redis_port is not None:
            updates["REDIS_PORT"] = str(request.redis_port)
        if request.redis_password is not None:
            updates["REDIS_PASSWORD"] = request.redis_password
        if request.redis_db is not None:
            updates["REDIS_DB"] = str(request.redis_db)

        # Celery配置
        if request.celery_broker_url is not None:
            updates["CELERY_BROKER_URL"] = request.celery_broker_url
        if request.celery_result_backend is not None:
            updates["CELERY_RESULT_BACKEND"] = request.celery_result_backend

        # 更新文件
        if not updates:
            formatter = create_formatter()
            return formatter.error(message="没有要更新的配置项")

        success = update_env_file(env_file, updates)

        if success:
            # 同时更新当前进程的环境变量
            for key, value in updates.items():
                os.environ[key] = value

            formatter = create_formatter()
            return formatter.success(
                message=f"服务配置已更新，文件: {env_file.name}。注意：部分配置需要重启服务才能生效。",
                data={"updated_keys": list(updates.keys())},
            )
        else:
            formatter = create_formatter()
            return formatter.error(message="更新配置文件失败")

    except Exception as e:
        logger.error(f"更新服务配置失败: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.error(message=f"更新服务配置失败: {str(e)}")


@router.post("/service-config/test-connection", summary="测试服务连接")
async def test_service_connection(
    service_type: str,  # tdengine 或 redis
    host: str,
    port: int,
    user: Optional[str] = None,
    password: Optional[str] = None,
    database: Optional[str] = None,
):
    """测试服务连接"""
    try:
        import asyncio
        import time

        start_time = time.time()

        if service_type == "tdengine":
            # 测试TDengine连接
            from app.core.tdengine_connector import TDengineConnector

            connector = TDengineConnector(
                host=host,
                port=port,
                user=user or "root",
                password=password or "taosdata",
                database=database or "test_db",
            )

            # 尝试连接
            await connector.test_connection()

            latency = int((time.time() - start_time) * 1000)

            formatter = create_formatter()
            return formatter.success(
                data={"success": True, "latency_ms": latency}, message=f"TDengine连接成功 ({latency}ms)"
            )

        elif service_type == "redis":
            # 测试Redis连接
            import redis.asyncio as redis

            r = redis.Redis(host=host, port=port, password=password, decode_responses=True, socket_connect_timeout=5)

            await r.ping()
            await r.close()

            latency = int((time.time() - start_time) * 1000)

            formatter = create_formatter()
            return formatter.success(
                data={"success": True, "latency_ms": latency}, message=f"Redis连接成功 ({latency}ms)"
            )
        else:
            formatter = create_formatter()
            return formatter.error(message=f"不支持的服务类型: {service_type}")

    except Exception as e:
        logger.error(f"测试连接失败: {str(e)}")
        formatter = create_formatter()
        return formatter.success(data={"success": False, "message": str(e)}, message="连接测试失败")
