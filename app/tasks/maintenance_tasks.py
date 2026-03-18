#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
维护任务
定期执行的维护和清理任务
"""

import asyncio
from datetime import datetime, timedelta

from app.celery_app import celery_app
from app.log import logger


@celery_app.task(
    name='maintenance.cleanup_old_alarms',
    soft_time_limit=600,
    time_limit=720,
)
def cleanup_old_alarms_task(days: int = 90):
    """
    清理旧的报警记录
    
    Args:
        days: 保留最近N天的记录，默认90天
    """
    task_id = celery_app.current_task.request.id
    start_time = datetime.now()
    
    try:
        logger.info(f"[Task {task_id}] 开始清理{days}天前的报警记录")
        
        from app.models.alarm import AlarmRecord, AlarmTriggerHistory
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            # 清理报警记录
            deleted_records = loop.run_until_complete(
                AlarmRecord.filter(
                    created_at__lt=cutoff_date,
                    status__in=['resolved', 'closed']
                ).delete()
            )
            
            # 清理触发历史
            deleted_history = loop.run_until_complete(
                AlarmTriggerHistory.filter(
                    created_at__lt=cutoff_date
                ).delete()
            )
            
            elapsed = (datetime.now() - start_time).total_seconds()
            logger.info(
                f"[Task {task_id}] 清理完成: "
                f"删除 {deleted_records} 条报警记录, "
                f"{deleted_history} 条触发历史, "
                f"耗时: {elapsed:.2f}s"
            )
            
            return {
                'status': 'success',
                'deleted_records': deleted_records,
                'deleted_history': deleted_history,
                'elapsed_time': elapsed,
            }
            
        finally:
            loop.close()
            
    except Exception as e:
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.error(f"[Task {task_id}] 清理失败: {str(e)}, 耗时: {elapsed:.2f}s")
        return {
            'status': 'failed',
            'error': str(e),
            'elapsed_time': elapsed,
        }


@celery_app.task(
    name='maintenance.refresh_rules_cache',
    soft_time_limit=60,
    time_limit=90,
)
def refresh_rules_cache_task():
    """
    刷新报警规则缓存
    """
    task_id = celery_app.current_task.request.id
    start_time = datetime.now()
    
    try:
        logger.info(f"[Task {task_id}] 开始刷新规则缓存")
        
        from app.services.alarm_detection import AlarmDetectionEngine
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            engine = AlarmDetectionEngine()
            loop.run_until_complete(engine.load_rules(force=True))
            
            elapsed = (datetime.now() - start_time).total_seconds()
            logger.info(f"[Task {task_id}] 规则缓存刷新完成, 耗时: {elapsed:.2f}s")
            
            return {
                'status': 'success',
                'elapsed_time': elapsed,
            }
            
        finally:
            loop.close()
            
    except Exception as e:
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.error(f"[Task {task_id}] 刷新缓存失败: {str(e)}, 耗时: {elapsed:.2f}s")
        return {
            'status': 'failed',
            'error': str(e),
            'elapsed_time': elapsed,
        }


@celery_app.task(
    name='maintenance.generate_statistics',
    soft_time_limit=300,
    time_limit=360,
)
def generate_statistics_task():
    """
    生成报警统计数据
    """
    task_id = celery_app.current_task.request.id
    start_time = datetime.now()
    
    try:
        logger.info(f"[Task {task_id}] 开始生成统计数据")
        
        from app.models.alarm import AlarmRecord
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            # 统计各状态的报警数量
            stats = {}
            
            for status in ['active', 'acknowledged', 'resolved', 'closed']:
                count = loop.run_until_complete(
                    AlarmRecord.filter(status=status).count()
                )
                stats[status] = count
            
            # 统计各级别的报警数量
            for level in ['warning', 'critical', 'emergency']:
                count = loop.run_until_complete(
                    AlarmRecord.filter(alarm_level=level).count()
                )
                stats[f'level_{level}'] = count
            
            elapsed = (datetime.now() - start_time).total_seconds()
            logger.info(f"[Task {task_id}] 统计完成, 耗时: {elapsed:.2f}s")
            
            return {
                'status': 'success',
                'statistics': stats,
                'elapsed_time': elapsed,
            }
            
        finally:
            loop.close()
            
    except Exception as e:
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.error(f"[Task {task_id}] 生成统计失败: {str(e)}, 耗时: {elapsed:.2f}s")
        return {
            'status': 'failed',
            'error': str(e),
            'elapsed_time': elapsed,
        }
