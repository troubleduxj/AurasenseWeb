# 清理无用脚本

## 要删除的文件

以下是之前创建的测试和多余的启动脚本，可以安全删除：

### 启动脚本（已被run.py替代）
- start_all.py
- start_all.bat
- start_all_single.py
- start_single.bat
- start_celery_worker.py
- start_celery_beat.py
- start_flower.py
- start_worker.bat
- start_beat.bat
- start_flower.bat
- start_backend_only.bat

### 测试脚本（可选保留）
- test_celery.py
- test_celery_simple.py
- check_status.py

### 工具脚本（可选保留）
- scripts/add_celery_config.py
- scripts/add_trigger_history_ui.py
- scripts/add_trigger_history_ui2.py
- scripts/check_alarm_info_data.py
- scripts/check_trigger_count.py

## 推荐保留

- **run.py** - 主启动脚本（已优化）
- **test_celery_simple.py** - 用于测试Celery
- **check_status.py** - 用于诊断服务状态

## 使用方法

### 启动所有服务（推荐）
```bash
python run.py
```

根据 app/.env.dev 配置自动启动：
- 后端服务（FastAPI）
- Celery Worker（如果启用）

### 配置文件
编辑 `app/.env.dev`：
```bash
CELERY_ENABLED=true
CELERY_WORKER_ENABLED=true
CELERY_BEAT_ENABLED=false
CELERY_FLOWER_ENABLED=false
```

### 单独启动Flower监控
```bash
python -m celery -A app.celery_app flower --port=5555
```

## 清理命令

如果确认要删除，运行：
```bash
python cleanup_scripts.py
```
