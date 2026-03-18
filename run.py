#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
后端服务启动脚本
根据配置自动启动后端和Celery Worker
"""

import os
import sys
import subprocess
import threading
import time
import uvicorn
import logging
import logging.config
from pathlib import Path

# 添加项目根目录到路径
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from app.settings.config import settings


def load_env_config():
    """加载.env配置"""
    env_file = project_root / "app" / ".env.dev"
    config = {}

    if env_file.exists():
        with open(env_file, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key, value = line.split("=", 1)
                    config[key.strip()] = value.strip()

    return config


def str_to_bool(value):
    """字符串转布尔值"""
    if isinstance(value, bool):
        return value
    return value.lower() in ("true", "1", "yes", "on")


def start_celery_worker(config):
    """在后台启动Celery Worker"""
    try:
        concurrency = config.get("CELERY_WORKER_CONCURRENCY", "4")

        print(f"[Celery] Starting Worker (concurrency={concurrency})...")

        # 设置环境变量
        env = os.environ.copy()
        env["PYTHONIOENCODING"] = "utf-8"

        # 启动Worker进程
        process = subprocess.Popen(
            [
                sys.executable,
                "-m",
                "celery",
                "-A",
                "app.celery_app",
                "worker",
                "--loglevel=info",
                f"--concurrency={concurrency}",
                "--pool=solo",
                "--queues=alarm_realtime,alarm_batch,maintenance",
            ],
            cwd=str(project_root),
            env=env,
            creationflags=subprocess.CREATE_NEW_CONSOLE if os.name == "nt" else 0,
        )

        print(f"[Celery] Worker started (PID: {process.pid})")
        return process

    except Exception as e:
        print(f"[Celery] Failed to start Worker: {str(e)}")
        return None


def main():
    """主函数"""
    # 配置日志
    logging.config.dictConfig(settings.LOGGING_CONFIG)
    logger = logging.getLogger(__name__)

    print("=" * 70)
    print("  Device Monitor V3 - Backend Service")
    print("=" * 70)

    # 加载配置
    config = load_env_config()

    # 检查Celery配置
    celery_enabled = str_to_bool(config.get("CELERY_ENABLED", "false"))
    worker_enabled = str_to_bool(config.get("CELERY_WORKER_ENABLED", "false"))

    print(f"\n[Config] CELERY_ENABLED: {celery_enabled}")
    print(f"[Config] CELERY_WORKER_ENABLED: {worker_enabled}")

    worker_process = None

    try:
        # 启动Celery Worker（如果启用）
        if celery_enabled and worker_enabled:
            worker_process = start_celery_worker(config)
            time.sleep(1)  # 等待Worker启动

        # 启动后端服务
        print(f"\n[Backend] Starting FastAPI on port {settings.PORT}...")
        print(f"[Backend] Host: 127.0.0.1:{settings.PORT}")
        print(f"[Backend] Logs: {settings.BASE_DIR}/logs")
        print(f"[Backend] API Docs: http://127.0.0.1:{settings.PORT}/docs")
        print("\n" + "=" * 70)
        print("  Press Ctrl+C to stop all services")
        print("=" * 70 + "\n")

        # 启动Uvicorn
        uvicorn.run(
            "app:app",  # 使用app:app（FastAPI实例在app/__init__.py中定义）
            host="0.0.0.0",  # 监听所有接口
            port=settings.PORT,
            reload=True,  # 启用热重载
            log_config=settings.LOGGING_CONFIG,
        )

    except KeyboardInterrupt:
        print("\n\n[System] Shutting down...")
        if worker_process:
            try:
                worker_process.terminate()
                print("[Celery] Worker stopped")
            except:
                pass
        print("[Backend] Service stopped")

    except Exception as e:
        logger.error(f"Failed to start server: {str(e)}")
        if worker_process:
            try:
                worker_process.terminate()
            except:
                pass
        sys.exit(1)


if __name__ == "__main__":
    main()
