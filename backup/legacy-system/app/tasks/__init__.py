#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Celery异步任务包
"""

from app.tasks.alarm_tasks import (
    check_device_alarm_task,
    batch_check_alarms_task,
    cleanup_expired_data_task,
    check_timeout_alarms_task,
)

from app.tasks.maintenance_tasks import (
    cleanup_old_alarms_task,
    refresh_rules_cache_task,
    generate_statistics_task,
)

__all__ = [
    # 报警任务
    'check_device_alarm_task',
    'batch_check_alarms_task',
    'cleanup_expired_data_task',
    'check_timeout_alarms_task',
    
    # 维护任务
    'cleanup_old_alarms_task',
    'refresh_rules_cache_task',
    'generate_statistics_task',
]
