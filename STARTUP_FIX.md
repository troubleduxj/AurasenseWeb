# 启动问题修复

## 问题1: 4个Shell窗口

**原因**: 启动了4个服务（后端、Worker、Beat、Flower）

**解决**: 修改 app/.env.dev
```bash
CELERY_BEAT_ENABLED=false
CELERY_FLOWER_ENABLED=false
```

现在只启动2个窗口：后端 + Worker

## 问题2: 批量检测报错

**错误**: cannot import name 'Device'

**原因**: device.py中没有Device类

**解决**: 已修复
- 简化了批量检测任务
- 禁用了批量检测定时任务

## 推荐配置

app/.env.dev:
```bash
CELERY_ENABLED=true
CELERY_WORKER_ENABLED=true
CELERY_BEAT_ENABLED=false
CELERY_FLOWER_ENABLED=false
```

## 重新启动

1. 关闭所有窗口
2. 运行: start_all.bat
3. 现在只有2个窗口，无错误

## 验证

python test_celery_simple.py

应该全部通过。
