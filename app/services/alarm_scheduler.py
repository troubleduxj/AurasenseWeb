#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报警监测定时任务调度器
负责定期执行报警相关的后台任务
"""

import asyncio
from datetime import datetime
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger

from app.services.alarm_detection import alarm_engine
from app.log import logger


class AlarmScheduler:
    """报警监测定时任务调度器"""
    
    def __init__(self):
        self.scheduler = AsyncIOScheduler()
        self._running = False
        self._start_time = None
        self._stats = {
            "timeout_checks": 0,
            "rule_refreshes": 0,
            "cleanup_runs": 0,
            "last_timeout_check": None,
            "last_rule_refresh": None,
            "last_cleanup": None,
            "errors": 0,
        }
    
    def start(self):
        """启动调度器"""
        if self._running:
            logger.warning("报警监测调度器已在运行中")
            return
        
        try:
            # 每分钟检查一次超时报警
            self.scheduler.add_job(
                self.check_timeout_alarms,
                trigger=IntervalTrigger(minutes=1),
                id='check_timeout_alarms',
                name='检查超时报警',
                max_instances=1,
                coalesce=True,
            )
            
            # 每5分钟刷新一次规则缓存
            self.scheduler.add_job(
                self.refresh_rules,
                trigger=IntervalTrigger(minutes=5),
                id='refresh_rules',
                name='刷新规则缓存',
                max_instances=1,
                coalesce=True,
            )
            
            # 每小时清理一次过期数据
            self.scheduler.add_job(
                self.cleanup_expired_data,
                trigger=IntervalTrigger(hours=1),
                id='cleanup_expired_data',
                name='清理过期数据',
                max_instances=1,
                coalesce=True,
            )
            
            self.scheduler.start()
            self._running = True
            self._start_time = datetime.now()
            logger.info("✅ 报警监测调度器已启动")
            
        except Exception as e:
            logger.error(f"❌ 启动报警监测调度器失败: {e}")
            raise
    
    def stop(self):
        """停止调度器"""
        if not self._running:
            logger.warning("报警监测调度器未在运行")
            return
        
        try:
            self.scheduler.shutdown(wait=True)
            self._running = False
            logger.info("✅ 报警监测调度器已停止")
            
        except Exception as e:
            logger.error(f"❌ 停止报警监测调度器失败: {e}")
    
    async def check_timeout_alarms(self):
        """检查超时报警并自动升级"""
        try:
            logger.debug("开始检查超时报警...")
            await alarm_engine.check_timeout_alarms()
            self._stats["timeout_checks"] += 1
            self._stats["last_timeout_check"] = datetime.now()
            logger.debug("超时报警检查完成")
            
        except Exception as e:
            self._stats["errors"] += 1
            logger.error(f"检查超时报警失败: {e}", exc_info=True)
    
    async def refresh_rules(self):
        """刷新规则缓存"""
        try:
            logger.debug("开始刷新规则缓存...")
            await alarm_engine.refresh_rules()
            self._stats["rule_refreshes"] += 1
            self._stats["last_rule_refresh"] = datetime.now()
            logger.info("✅ 报警规则缓存已刷新")
            
        except Exception as e:
            self._stats["errors"] += 1
            logger.error(f"刷新规则缓存失败: {e}", exc_info=True)
    
    async def cleanup_expired_data(self):
        """清理过期的缓存数据"""
        try:
            logger.debug("开始清理过期缓存数据...")
            
            # 清理触发计数缓存（超过1小时未触发的）
            now = datetime.now()
            cleaned_count = 0
            
            # 清理变化率缓存（超过10分钟未更新的）
            for device_code in list(alarm_engine._last_values.keys()):
                device_data = alarm_engine._last_values[device_code]
                for field_code in list(device_data.keys()):
                    last_time = device_data[field_code].get("time")
                    if last_time:
                        elapsed = (now - last_time).total_seconds()
                        if elapsed > 600:  # 10分钟
                            del device_data[field_code]
                            cleaned_count += 1
                
                # 如果设备没有任何字段数据了，删除设备
                if not device_data:
                    del alarm_engine._last_values[device_code]
            
            self._stats["cleanup_runs"] += 1
            self._stats["last_cleanup"] = datetime.now()
            
            if cleaned_count > 0:
                logger.info(f"✅ 已清理 {cleaned_count} 条过期缓存数据")
            else:
                logger.debug("清理完成，无过期数据")
                
        except Exception as e:
            self._stats["errors"] += 1
            logger.error(f"清理过期数据失败: {e}", exc_info=True)
    
    def get_status(self) -> dict:
        """获取调度器状态"""
        jobs_info = []
        if self._running:
            for job in self.scheduler.get_jobs():
                next_run = job.next_run_time
                jobs_info.append({
                    "id": job.id,
                    "name": job.name,
                    "next_run": next_run.isoformat() if next_run else None,
                })
        
        uptime_seconds = 0
        if self._start_time:
            uptime_seconds = int((datetime.now() - self._start_time).total_seconds())
        
        return {
            "running": self._running,
            "start_time": self._start_time.isoformat() if self._start_time else None,
            "uptime_seconds": uptime_seconds,
            "jobs": jobs_info,
            "stats": {
                **self._stats,
                "last_timeout_check": self._stats["last_timeout_check"].isoformat() if self._stats["last_timeout_check"] else None,
                "last_rule_refresh": self._stats["last_rule_refresh"].isoformat() if self._stats["last_rule_refresh"] else None,
                "last_cleanup": self._stats["last_cleanup"].isoformat() if self._stats["last_cleanup"] else None,
            }
        }


# 全局单例
alarm_scheduler = AlarmScheduler()

