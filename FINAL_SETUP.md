# 使用 python run.py 启动后端

## ✅ 推荐方式

使用现有的 `run.py` 脚本启动后端和Celery Worker：

```bash
python run.py
```

## 功能

`run.py` 会自动：
1. ✅ 启动后端服务（FastAPI）- 端口8001
2. ✅ 根据配置启动Celery Worker（如果启用）
3. ✅ 集成日志系统
4. ✅ 优雅关闭（Ctrl+C）

## 配置

在 `app/.env.dev` 中控制：

```bash
# 是否启用Celery
CELERY_ENABLED=true

# 是否启动Worker
CELERY_WORKER_ENABLED=true

# Worker并发数
CELERY_WORKER_CONCURRENCY=4
```

## 启动示例

```bash
# 激活虚拟环境
.venv\Scripts\activate

# 启动后端（会自动启动Worker）
python run.py
```

## 输出示例

```
======================================================================
  Device Monitor V3 - Backend Service
======================================================================

[Config] CELERY_ENABLED: True
[Config] CELERY_WORKER_ENABLED: True

[Celery] Starting Worker (concurrency=4)...
[Celery] Worker started (PID: 12345)

[Backend] Starting FastAPI on port 8001...
[Backend] Host: 127.0.0.1:8001
[Backend] Logs: D:\Cursor\Project\DeviceMonitorV3-HLZG\logs
[Backend] API Docs: http://127.0.0.1:8001/docs

======================================================================
  Press Ctrl+C to stop all services
======================================================================

INFO:     Uvicorn running on http://0.0.0.0:8001
INFO:     Application startup complete.
```

## 访问

- **后端API**: http://localhost:8001
- **API文档**: http://localhost:8001/docs
- **前端**: http://localhost:5173 (需要单独启动)

## 停止

按 `Ctrl+C` 会自动停止后端和Worker。

## 无用脚本清理

以下脚本已不需要，可以删除：

- ❌ start_all.py
- ❌ start_all.bat
- ❌ start_all_single.py
- ❌ start_single.bat
- ❌ start_worker.bat
- ❌ start_beat.bat
- ❌ start_flower.bat
- ❌ start_celery_worker.py
- ❌ start_celery_beat.py
- ❌ start_flower.py
- ❌ test_celery.py
- ❌ test_celery_simple.py
- ❌ check_status.py
- ❌ start_backend_only.bat

## 保留的脚本

- ✅ run.py - 主启动脚本
- ✅ scripts/add_celery_config.py - 配置脚本

## 总结

**使用 `python run.py` 启动所有服务，简单高效！** 🚀
