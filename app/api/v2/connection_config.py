#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
连接配置管理API
用于前端"连接配置"页面管理TDengine、Redis等服务配置
"""

import os
from typing import Dict, Optional
from pathlib import Path
from pydantic import BaseModel, Field
from fastapi import APIRouter
from app.core.response_formatter_v2 import create_formatter
from app.log import logger

router = APIRouter(prefix="/connection-config", tags=["连接配置管理"])


class TDengineConfig(BaseModel):
    """TDengine配置模型"""

    host: str = Field(default="localhost", description="主机地址")
    port: int = Field(default=6041, description="端口")
    user: str = Field(default="root", description="用户名")
    password: str = Field(default="", description="密码")
    database: str = Field(default="test_db", description="数据库名")
    is_connected: bool = Field(default=False, description="连接状态")
    password_set: bool = Field(default=False, description="是否已设置密码")


class RedisConfig(BaseModel):
    """Redis配置模型"""

    host: str = Field(default="localhost", description="主机地址")
    port: int = Field(default=6379, description="端口")
    password: Optional[str] = Field(default=None, description="密码")
    db: int = Field(default=0, description="数据库号")
    is_connected: bool = Field(default=False, description="连接状态")
    password_set: bool = Field(default=False, description="是否已设置密码")


class ConnectionConfigResponse(BaseModel):
    """连接配置响应"""

    tdengine: TDengineConfig
    redis: RedisConfig


class TDengineConfigUpdate(BaseModel):
    """TDengine配置更新"""

    host: Optional[str] = None
    port: Optional[int] = None
    user: Optional[str] = None
    password: Optional[str] = None
    database: Optional[str] = None


class RedisConfigUpdate(BaseModel):
    """Redis配置更新"""

    host: Optional[str] = None
    port: Optional[int] = None
    password: Optional[str] = None
    db: Optional[int] = None


def get_env_file_path() -> Path:
    """获取当前环境的.env文件路径"""
    env = os.getenv("APP_ENV", "dev")
    base_dir = Path(__file__).parent.parent.parent.parent  # app目录

    if env == "dev":
        env_file = base_dir / ".env.dev"
    else:
        env_file = base_dir / ".env.prod"

    # 如果指定的环境文件不存在，回退到默认的.env文件
    if not env_file.exists():
        env_file = base_dir / ".env"

    return env_file


def parse_env_file(env_file: Path) -> Dict[str, str]:
    """解析.env文件"""
    config = {}

    if not env_file.exists():
        return config

    with open(env_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#") or line.startswith("//"):
                continue

            if "=" in line:
                key, value = line.split("=", 1)
                key = key.strip()
                value = value.strip()
                # 去除引号
                if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
                    value = value[1:-1]
                config[key] = value

    return config


def update_env_file(updates: Dict[str, str]) -> bool:
    """更新.env文件"""
    try:
        env_file = get_env_file_path()
        lines = []
        existing_keys = set()

        if env_file.exists():
            with open(env_file, "r", encoding="utf-8") as f:
                lines = f.readlines()

        # 更新现有行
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
                    new_value = updates[key]
                    # 保留注释部分
                    comment = ""
                    if "#" in line:
                        comment = " " + line[line.index("#") :].strip()
                    elif "//" in line:
                        comment = " " + line[line.index("//") :].strip()

                    updated_lines.append(f"{key}={new_value}{comment}\n")
                    existing_keys.add(key)
                    continue

            updated_lines.append(line)

        # 添加新的配置项
        for key, value in updates.items():
            if key not in existing_keys:
                updated_lines.append(f"{key}={value}\n")

        # 写回文件
        with open(env_file, "w", encoding="utf-8") as f:
            f.writelines(updated_lines)

        return True

    except (OSError, IOError) as e:
        logger.error(f"更新.env文件失败: 文件操作错误 - {str(e)}")
        return False
    except (ValueError, TypeError) as e:
        logger.warning(f"更新.env文件失败: 数据格式错误 - {str(e)}")
        return False
    except Exception as e:
        logger.error(f"更新.env文件失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        return False


@router.get("", summary="获取连接配置")
async def get_connection_config():
    """获取当前连接配置（从环境变量）"""
    try:
        env_file = get_env_file_path()
        config = parse_env_file(env_file)

        # 构建响应
        response = ConnectionConfigResponse(
            tdengine=TDengineConfig(
                host=config.get("TDENGINE_HOST", "localhost"),
                port=int(config.get("TDENGINE_PORT", "6041")),
                user=config.get("TDENGINE_USER", "root"),
                password="",  # 不返回密码
                database=config.get("TDENGINE_DATABASE", "test_db"),
                is_connected=False,  # 需要实际测试
                password_set=bool(config.get("TDENGINE_PASSWORD")),
            ),
            redis=RedisConfig(
                host=config.get("REDIS_HOST", "localhost"),
                port=int(config.get("REDIS_PORT", "6379")),
                password=None,  # 不返回密码
                db=int(config.get("REDIS_DB", "0")),
                is_connected=False,  # 需要实际测试
                password_set=bool(config.get("REDIS_PASSWORD")),
            ),
        )

        formatter = create_formatter()
        return formatter.success(data=response.model_dump(), message="获取连接配置成功")

    except (OSError, IOError) as e:
        logger.error(f"获取连接配置失败: 文件操作错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.internal_error(message=f"获取连接配置失败: 无法读取配置文件")
    except (ValueError, TypeError) as e:
        logger.warning(f"获取连接配置失败: 数据解析错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"配置数据格式错误: {str(e)}")
    except Exception as e:
        logger.error(f"获取连接配置失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message=f"获取连接配置失败: {str(e)}")


@router.put("/tdengine", summary="更新TDengine配置")
async def update_tdengine_config(config: TDengineConfigUpdate):
    """更新TDengine配置"""
    try:
        updates = {}

        if config.host is not None:
            updates["TDENGINE_HOST"] = config.host
        if config.port is not None:
            updates["TDENGINE_PORT"] = str(config.port)
        if config.user is not None:
            updates["TDENGINE_USER"] = config.user
        if config.database is not None:
            updates["TDENGINE_DATABASE"] = config.database
        if config.password is not None and config.password:
            updates["TDENGINE_PASSWORD"] = config.password

        if not updates:
            formatter = create_formatter()
            return formatter.error(message="没有要更新的配置项")

        success = update_env_file(updates)

        if success:
            # 更新当前进程环境变量
            for key, value in updates.items():
                os.environ[key] = value

            formatter = create_formatter()
            return formatter.success(
                message="TDengine配置已更新，请重启后端服务以生效", data={"updated_keys": list(updates.keys())}
            )
        else:
            formatter = create_formatter()
            return formatter.error(message="更新配置文件失败")

    except (OSError, IOError) as e:
        logger.error(f"更新TDengine配置失败: 文件操作错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.internal_error(message=f"更新TDengine配置失败: 无法写入配置文件")
    except (ValueError, TypeError) as e:
        logger.warning(f"更新TDengine配置失败: 数据验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"配置数据格式错误: {str(e)}")
    except Exception as e:
        logger.error(f"更新TDengine配置失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message=f"更新失败: {str(e)}")


@router.put("/redis", summary="更新Redis配置")
async def update_redis_config(config: RedisConfigUpdate):
    """更新Redis配置"""
    try:
        updates = {}

        if config.host is not None:
            updates["REDIS_HOST"] = config.host
        if config.port is not None:
            updates["REDIS_PORT"] = str(config.port)
        if config.db is not None:
            updates["REDIS_DB"] = str(config.db)
        if config.password is not None and config.password:
            updates["REDIS_PASSWORD"] = config.password

        if not updates:
            formatter = create_formatter()
            return formatter.error(message="没有要更新的配置项")

        success = update_env_file(updates)

        if success:
            # 更新当前进程环境变量
            for key, value in updates.items():
                os.environ[key] = value

            formatter = create_formatter()
            return formatter.success(
                message="Redis配置已更新，请重启后端服务以生效", data={"updated_keys": list(updates.keys())}
            )
        else:
            formatter = create_formatter()
            return formatter.error(message="更新配置文件失败")

    except (OSError, IOError) as e:
        logger.error(f"更新Redis配置失败: 文件操作错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.internal_error(message=f"更新Redis配置失败: 无法写入配置文件")
    except (ValueError, TypeError) as e:
        logger.warning(f"更新Redis配置失败: 数据验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"配置数据格式错误: {str(e)}")
    except Exception as e:
        logger.error(f"更新Redis配置失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message=f"更新失败: {str(e)}")


@router.post("/test-connection", summary="测试服务连接")
async def test_connection(
    service_type: str,
    host: str,
    port: int,
    user: Optional[str] = None,
    password: Optional[str] = None,
    database: Optional[str] = None,
):
    """测试服务连接"""
    try:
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

    except (OSError, IOError, ConnectionError) as e:
        logger.warning(f"测试连接失败: 连接错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.success(data={"success": False, "message": f"连接失败: {str(e)}"}, message="连接测试失败")
    except (ValueError, TypeError) as e:
        logger.warning(f"测试连接失败: 参数错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"测试参数错误: {str(e)}")
    except Exception as e:
        logger.error(f"测试连接失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message=f"连接测试失败: {str(e)}")
