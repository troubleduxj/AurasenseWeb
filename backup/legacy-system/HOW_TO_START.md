# 启动方式说明

## 🚀 统一启动命令

现在使用统一的启动命令：

```bash
python run.py
```

## ⚙️ 配置控制

通过 `app/.env.dev` 配置文件控制启动行为：

```bash
# Celery异步任务配置
CELERY_ENABLED=true              # 是否启用Celery
CELERY_WORKER_ENABLED=true       # 是否自动启动Worker
CELERY_WORKER_CONCURRENCY=4      # Worker并发数
```

## 📊 启动模式

### 模式1：后端 + Worker（推荐）

**配置**:
```bash
CELERY_ENABLED=true
CELERY_WORKER_ENABLED=true
```

**启动**:
```bash
python run.py
```

**效果**:
- ✅ 后端服务 (127.0.0.1:8001)
- ✅ Celery Worker (新窗口)

### 模式2：仅后端

**配置**:
```bash
CELERY_ENABLED=false
```

**启动**:
```bash
python run.py
```

**效果**:
- ✅ 后端服务 (127.0.0.1:8001)

## 📝 启动日志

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

INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8001
```

## 🛑 停止服务

在运行窗口按 `Ctrl+C`，会自动停止所有服务。

## 🔧 手动启动Worker（可选）

如果需要单独启动Worker：

```bash
celery -A app.celery_app worker --loglevel=info --concurrency=4 --pool=solo
```

## 📚 访问地址

- **后端API**: http://127.0.0.1:8001
- **API文档**: http://127.0.0.1:8001/docs
- **前端**: http://localhost:5173 (需单独启动)

## ✅ 优势

1. **统一命令**: 只需 `python run.py`
2. **配置驱动**: 通过配置文件控制
3. **自动管理**: 自动启动和停止Worker
4. **简洁清晰**: 减少脚本文件

## 🗑️ 已删除的文件

以下旧的启动脚本已删除：
- start_all.py / start_all.bat
- start_all_single.py / start_single.bat
- start_backend_only.bat
- start_celery_worker.py
- start_celery_beat.py
- start_flower.py
- start_worker.bat
- start_flower.bat

现在只需要 `python run.py` 即可！
