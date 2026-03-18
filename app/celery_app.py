#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Celery应用配置
用于异步任务处理，特别是报警检测
"""

from celery import Celery
from celery.schedules import crontab
from kombu import Exchange, Queue

# 导入配置
try:
    from app.settings.config import settings
    
    # Redis配置
    REDIS_HOST = getattr(settings, 'REDIS_HOST', 'localhost')
    REDIS_PORT = getattr(settings, 'REDIS_PORT', 6379)
    REDIS_PASSWORD = getattr(settings, 'REDIS_PASSWORD', None)
    
    # 构建Redis URL
    if REDIS_PASSWORD:
        redis_url = f'redis://:{REDIS_PASSWORD}@{REDIS_HOST}:{REDIS_PORT}'
    else:
        redis_url = f'redis://{REDIS_HOST}:{REDIS_PORT}'
    
except Exception as e:
    print(f"Warning: Could not load settings, using defaults: {e}")
    redis_url = 'redis://localhost:6379'

# 创建Celery应用
celery_app = Celery(
    'devicemonitor',
    broker=f'{redis_url}/1',  # 使用Redis DB 1作为broker
    backend=f'{redis_url}/2',  # 使用Redis DB 2作为backend
    include=[
        'app.tasks.alarm_tasks',
        'app.tasks.maintenance_tasks',
    ]
)

# Celery配置
celery_app.conf.update(
    # 序列化
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    
    # 时区
    timezone='Asia/Shanghai',
    enable_utc=True,
    
    # 任务执行
    task_track_started=True,
    task_time_limit=60,  # 硬超时60秒
    task_soft_time_limit=50,  # 软超时50秒
    task_acks_late=True,  # 任务执行完成后才确认
    task_reject_on_worker_lost=True,  # Worker丢失时拒绝任务
    
    # Worker配置
    worker_prefetch_multiplier=4,  # 每个Worker预取4个任务
    worker_max_tasks_per_child=1000,  # 每个Worker子进程最多执行1000个任务后重启
    worker_disable_rate_limits=False,
    
    # 结果后端
    result_expires=3600,  # 结果保留1小时
    result_backend_transport_options={
        'master_name': 'mymaster',
    },
    
    # 任务路由
    task_routes={
        'alarm.check_device': {'queue': 'alarm_realtime'},
        'alarm.batch_check': {'queue': 'alarm_batch'},
        'alarm.cleanup': {'queue': 'maintenance'},
        'maintenance.*': {'queue': 'maintenance'},
    },
    
    # 队列定义
    task_queues=(
        Queue('alarm_realtime', Exchange('alarm_realtime'), routing_key='alarm.realtime',
              queue_arguments={'x-max-priority': 10}),
        Queue('alarm_batch', Exchange('alarm_batch'), routing_key='alarm.batch'),
        Queue('maintenance', Exchange('maintenance'), routing_key='maintenance'),
    ),
    
    # 默认队列
    task_default_queue='alarm_realtime',
    task_default_exchange='alarm_realtime',
    task_default_routing_key='alarm.realtime',
    
    # 任务优先级
    task_default_priority=5,
    
    # 重试配置
    task_autoretry_for=(Exception,),
    task_max_retries=3,
    task_default_retry_delay=60,  # 重试延迟60秒
    
    # 监控
    worker_send_task_events=True,
    task_send_sent_event=True,
)

# 定时任务配置（默认禁用，可根据需要启用）
celery_app.conf.beat_schedule = {
    # 每5分钟批量检测一次（补偿机制）- 暂时禁用
    # 'batch-check-alarms-every-5-minutes': {
    #     'task': 'alarm.batch_check',
    #     'schedule': 300.0,  # 5分钟
    #     'options': {'queue': 'alarm_batch'},
    # },
    
    # 每小时清理一次过期数据
    'cleanup-expired-data-hourly': {
        'task': 'alarm.cleanup',
        'schedule': crontab(minute=0),  # 每小时整点
        'options': {'queue': 'maintenance'},
    },
    
    # 每天凌晨2点清理旧报警记录
    'cleanup-old-alarms-daily': {
        'task': 'maintenance.cleanup_old_alarms',
        'schedule': crontab(hour=2, minute=0),  # 每天凌晨2点
        'options': {'queue': 'maintenance'},
    },
    
    # 每天凌晨3点刷新规则缓存
    'refresh-rules-cache-daily': {
        'task': 'maintenance.refresh_rules_cache',
        'schedule': crontab(hour=3, minute=0),  # 每天凌晨3点
        'options': {'queue': 'maintenance'},
    },
}

# 日志配置
celery_app.conf.update(
    worker_log_format='[%(asctime)s: %(levelname)s/%(processName)s] %(message)s',
    worker_task_log_format='[%(asctime)s: %(levelname)s/%(processName)s] [%(task_name)s(%(task_id)s)] %(message)s',
)


if __name__ == '__main__':
    celery_app.start()
