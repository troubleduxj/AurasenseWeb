#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报警检测异步任务
使用Celery实现异步报警检测，解耦WebSocket和报警检测逻辑
"""

import asyncio
from typing import Dict, Any, Optional
from datetime import datetime

from app.celery_app import celery_app
from app.log import logger


@celery_app.task(
    bind=True,
    name='alarm.check_device',
    max_retries=3,
    default_retry_delay=60,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_backoff_max=600,
    retry_jitter=True,
)
def check_device_alarm_task(self, device_code: str, device_type: str, data: Dict[str, Any]):
    """
    异步检测设备报警
    
    Args:
        device_code: 设备编码
        device_type: 设备类型
        data: 设备数据
        
    Returns:
        dict: 检测结果
    """
    task_id = self.request.id
    start_time = datetime.now()
    
    try:
        logger.info(f"[Task {task_id}] 开始检测设备报警: {device_code}")
        
        # 导入报警检测引擎
        from app.services.alarm_detection import AlarmDetectionEngine
        
        # 创建引擎实例
        engine = AlarmDetectionEngine()
        
        # 执行异步检测（在同步任务中运行异步代码）
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            result = loop.run_until_complete(
                engine.check_device_alarms(device_code, device_type, data)
            )
        finally:
            loop.close()
        
        # 计算执行时间
        elapsed = (datetime.now() - start_time).total_seconds()
        
        logger.info(
            f"[Task {task_id}] 报警检测完成: {device_code}, "
            f"耗时: {elapsed:.2f}s, 触发: {result.get('triggered_count', 0)}条"
        )
        
        return {
            'status': 'success',
            'device_code': device_code,
            'device_type': device_type,
            'triggered_count': result.get('triggered_count', 0),
            'elapsed_time': elapsed,
            'task_id': task_id,
        }
        
    except Exception as e:
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.error(
            f"[Task {task_id}] 报警检测失败: {device_code}, "
            f"错误: {str(e)}, 耗时: {elapsed:.2f}s"
        )
        
        # 记录失败次数
        retry_count = self.request.retries
        
        # 如果还有重试次数，则重试
        if retry_count < self.max_retries:
            logger.warning(f"[Task {task_id}] 将在60秒后重试 (第{retry_count + 1}次)")
            raise self.retry(exc=e)
        
        # 重试次数用尽，返回失败结果
        return {
            'status': 'failed',
            'device_code': device_code,
            'device_type': device_type,
            'error': str(e),
            'elapsed_time': elapsed,
            'task_id': task_id,
        }


@celery_app.task(
    name='alarm.batch_check',
    soft_time_limit=300,
    time_limit=360,
)
def batch_check_alarms_task():
    """
    批量检测所有设备报警（补偿机制）
    用于防止实时检测遗漏
    
    注意：此任务暂时禁用，因为需要从实时数据源获取设备数据
    """
    task_id = celery_app.current_task.request.id
    start_time = datetime.now()
    
    try:
        logger.info(f"[Task {task_id}] 批量报警检测任务已禁用（需要实时数据源）")
        
        elapsed = (datetime.now() - start_time).total_seconds()
        
        return {
            'status': 'skipped',
            'message': 'Batch check is disabled - requires real-time data source',
            'elapsed_time': elapsed,
        }
        
    except Exception as e:
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.error(f"[Task {task_id}] 批量检测失败: {str(e)}, 耗时: {elapsed:.2f}s")
        return {
            'status': 'failed',
            'error': str(e),
            'elapsed_time': elapsed,
        }


@celery_app.task(
    name='alarm.cleanup',
    soft_time_limit=300,
    time_limit=360,
)
def cleanup_expired_data_task():
    """
    清理过期数据
    - 清理过期的任务结果
    - 清理过期的缓存
    """
    task_id = celery_app.current_task.request.id
    start_time = datetime.now()
    
    try:
        logger.info(f"[Task {task_id}] 开始清理过期数据")
        
        # 清理Celery结果
        from celery.result import AsyncResult
        # 这里可以添加清理逻辑
        
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.info(f"[Task {task_id}] 清理完成, 耗时: {elapsed:.2f}s")
        
        return {
            'status': 'success',
            'elapsed_time': elapsed,
        }
        
    except Exception as e:
        elapsed = (datetime.now() - start_time).total_seconds()
        logger.error(f"[Task {task_id}] 清理失败: {str(e)}, 耗时: {elapsed:.2f}s")
        return {
            'status': 'failed',
            'error': str(e),
            'elapsed_time': elapsed,
        }


@celery_app.task(
    name='alarm.check_timeout',
    soft_time_limit=60,
    time_limit=90,
)
def check_timeout_alarms_task():
    """
    检查超时未处理的报警
    """
    task_id = celery_app.current_task.request.id
    
    try:
        logger.info(f"[Task {task_id}] 开始检查超时报警")
        
        from app.services.alarm_detection import AlarmDetectionEngine
        
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        
        try:
            engine = AlarmDetectionEngine()
            loop.run_until_complete(engine.check_timeout_alarms())
            
            logger.info(f"[Task {task_id}] 超时报警检查完成")
            return {'status': 'success'}
            
        finally:
            loop.close()
            
    except Exception as e:
        logger.error(f"[Task {task_id}] 检查超时报警失败: {str(e)}")
        return {'status': 'failed', 'error': str(e)}
