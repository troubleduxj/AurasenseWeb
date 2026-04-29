#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报警监控 API
提供报警引擎和调度器的监控接口
"""

from datetime import datetime
from fastapi import APIRouter, Query, HTTPException
from tortoise.exceptions import DoesNotExist, IntegrityError

from app.services.alarm_detection import alarm_engine
from app.services.alarm_scheduler import alarm_scheduler
from app.models.alarm import AlarmRecord, AlarmRule
from app.core.response_formatter_v2 import create_formatter
from app.log import logger

router = APIRouter(tags=["报警监控"])


@router.get("/status", summary="获取报警系统整体状态")
async def get_alarm_system_status():
    """获取报警系统整体运行状态"""
    try:
        # 1. 获取报警引擎状态
        cache_info = alarm_engine.get_cache_info()
        
        # 2. 获取调度器状态
        scheduler_status = alarm_scheduler.get_status()
        
        # 3. 获取报警统计
        total_rules = await AlarmRule.all().count()
        enabled_rules = await AlarmRule.filter(is_enabled=True).count()
        
        active_alarms = await AlarmRecord.filter(status="active").count()
        pending_alarms = await AlarmRecord.filter(
            status="active",
            acknowledged_at__isnull=True
        ).count()
        
        # 4. 获取最近的报警
        recent_alarms = await AlarmRecord.filter(
            status="active"
        ).order_by("-triggered_at").limit(5).values(
            "id", "alarm_title", "alarm_level", "device_code", "triggered_at"
        )
        
        formatter = create_formatter()
        return formatter.success(
            data={
                "system_status": "running" if scheduler_status["running"] else "stopped",
                "engine": {
                    "status": "running",
                    "cache_info": cache_info,
                    "active_alarms_count": len(alarm_engine._active_alarms),
                    "maintenance_devices_count": len(alarm_engine._maintenance_cache),
                    "trigger_counts": len(alarm_engine._trigger_counts),
                },
                "scheduler": scheduler_status,
                "statistics": {
                    "total_rules": total_rules,
                    "enabled_rules": enabled_rules,
                    "active_alarms": active_alarms,
                    "pending_alarms": pending_alarms,
                },
                "recent_alarms": recent_alarms,
                "timestamp": datetime.now().isoformat(),
            },
            message="报警系统运行正常"
        )
        
    except DoesNotExist:
        logger.warning("获取报警系统状态失败: 资源不存在")
        formatter = create_formatter()
        return formatter.not_found(message="获取状态失败: 请求的资源不存在")
    except IntegrityError as e:
        logger.warning(f"获取报警系统状态失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message="获取状态失败: 数据完整性约束冲突")
    except HTTPException:
        raise
    except (ValueError, TypeError) as e:
        logger.warning(f"获取报警系统状态失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取状态失败: {str(e)}")
    except RuntimeError as e:
        logger.error(f"获取报警系统状态失败: 运行时错误 - {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="获取状态失败: 运行时异常")


@router.get("/engine/status", summary="获取报警引擎状态")
async def get_alarm_engine_status():
    """获取报警引擎详细状态"""
    try:
        cache_info = alarm_engine.get_cache_info()
        
        # 获取活跃报警详情
        active_alarms_detail = {}
        for device_code, rules in alarm_engine._active_alarms.items():
            active_alarms_detail[device_code] = {
                rule_code: alarm_id 
                for rule_code, alarm_id in rules.items()
            }
        
        # 获取维护设备列表
        maintenance_devices = list(alarm_engine._maintenance_cache.keys())
        
        formatter = create_formatter()
        return formatter.success(
            data={
                "status": "running",
                "cache_info": cache_info,
                "active_alarms": active_alarms_detail,
                "active_alarms_count": len(alarm_engine._active_alarms),
                "maintenance_devices": maintenance_devices,
                "maintenance_devices_count": len(maintenance_devices),
                "trigger_counts_devices": len(alarm_engine._trigger_counts),
                "last_values_devices": len(alarm_engine._last_values),
                "recovery_counts_devices": len(alarm_engine._recovery_counts),
            },
            message="报警引擎运行正常"
        )
        
    except DoesNotExist:
        logger.warning("获取报警引擎状态失败: 资源不存在")
        formatter = create_formatter()
        return formatter.not_found(message="获取状态失败: 请求的资源不存在")
    except IntegrityError as e:
        logger.warning(f"获取报警引擎状态失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message="获取状态失败: 数据完整性约束冲突")
    except HTTPException:
        raise
    except (ValueError, TypeError) as e:
        logger.warning(f"获取报警引擎状态失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取状态失败: {str(e)}")
    except RuntimeError as e:
        logger.error(f"获取报警引擎状态失败: 运行时错误 - {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="获取状态失败: 运行时异常")


@router.get("/scheduler/status", summary="获取调度器状态")
async def get_scheduler_status():
    """获取调度器详细状态"""
    try:
        status = alarm_scheduler.get_status()
        
        formatter = create_formatter()
        return formatter.success(
            data=status,
            message="调度器运行正常" if status["running"] else "调度器未运行"
        )
        
    except HTTPException:
        raise
    except (ValueError, TypeError) as e:
        logger.warning(f"获取调度器状态失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取状态失败: {str(e)}")
    except RuntimeError as e:
        logger.error(f"获取调度器状态失败: 运行时错误 - {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="获取状态失败: 运行时异常")


@router.post("/engine/refresh", summary="刷新报警规则缓存")
async def refresh_alarm_rules():
    """手动刷新报警规则缓存"""
    try:
        await alarm_engine.refresh_rules()
        
        cache_info = alarm_engine.get_cache_info()
        
        formatter = create_formatter()
        return formatter.success(
            data=cache_info,
            message="规则缓存已刷新"
        )
        
    except DoesNotExist:
        logger.warning("刷新规则缓存失败: 资源不存在")
        formatter = create_formatter()
        return formatter.not_found(message="刷新失败: 请求的资源不存在")
    except IntegrityError as e:
        logger.warning(f"刷新规则缓存失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message="刷新失败: 数据完整性约束冲突")
    except HTTPException:
        raise
    except (ValueError, TypeError) as e:
        logger.warning(f"刷新规则缓存失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"刷新失败: {str(e)}")
    except RuntimeError as e:
        logger.error(f"刷新规则缓存失败: 运行时错误 - {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="刷新失败: 运行时异常")


@router.get("/statistics", summary="获取报警统计信息")
async def get_alarm_statistics(
    days: int = Query(7, description="统计天数", ge=1, le=90)
):
    """获取报警统计信息"""
    try:
        from datetime import timedelta
        
        start_date = datetime.now() - timedelta(days=days)
        
        # 按级别统计
        level_stats = {}
        for level in ["info", "warning", "critical", "emergency"]:
            count = await AlarmRecord.filter(
                triggered_at__gte=start_date,
                alarm_level=level
            ).count()
            level_stats[level] = count
        
        # 按状态统计
        status_stats = {}
        for status in ["active", "acknowledged", "resolved"]:
            count = await AlarmRecord.filter(
                triggered_at__gte=start_date,
                status=status
            ).count()
            status_stats[status] = count
        
        # 按设备类型统计
        device_type_stats = await AlarmRecord.filter(
            triggered_at__gte=start_date
        ).group_by("device_type_code").count()
        
        # 总数
        total_alarms = await AlarmRecord.filter(
            triggered_at__gte=start_date
        ).count()
        
        # 平均响应时间（确认时间 - 触发时间）
        acknowledged_alarms = await AlarmRecord.filter(
            triggered_at__gte=start_date,
            acknowledged_at__isnull=False
        ).all()
        
        avg_response_time = 0
        if acknowledged_alarms:
            total_response_time = sum(
                (alarm.acknowledged_at - alarm.triggered_at).total_seconds()
                for alarm in acknowledged_alarms
            )
            avg_response_time = int(total_response_time / len(acknowledged_alarms))
        
        # 平均解决时间（解决时间 - 触发时间）
        resolved_alarms = await AlarmRecord.filter(
            triggered_at__gte=start_date,
            resolved_at__isnull=False
        ).all()
        
        avg_resolution_time = 0
        if resolved_alarms:
            total_resolution_time = sum(
                (alarm.resolved_at - alarm.triggered_at).total_seconds()
                for alarm in resolved_alarms
            )
            avg_resolution_time = int(total_resolution_time / len(resolved_alarms))
        
        formatter = create_formatter()
        return formatter.success(
            data={
                "period_days": days,
                "start_date": start_date.isoformat(),
                "total_alarms": total_alarms,
                "level_stats": level_stats,
                "status_stats": status_stats,
                "device_type_stats": device_type_stats,
                "avg_response_time_seconds": avg_response_time,
                "avg_resolution_time_seconds": avg_resolution_time,
            },
            message="统计信息获取成功"
        )
        
    except DoesNotExist:
        logger.warning("获取报警统计失败: 资源不存在")
        formatter = create_formatter()
        return formatter.not_found(message="获取统计失败: 请求的资源不存在")
    except IntegrityError as e:
        logger.warning(f"获取报警统计失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message="获取统计失败: 数据完整性约束冲突")
    except HTTPException:
        raise
    except (ValueError, TypeError) as e:
        logger.warning(f"获取报警统计失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取统计失败: {str(e)}")
    except RuntimeError as e:
        logger.error(f"获取报警统计失败: 运行时错误 - {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="获取统计失败: 运行时异常")


@router.get("/health", summary="健康检查")
async def health_check():
    """报警系统健康检查"""
    try:
        # 检查调度器
        scheduler_running = alarm_scheduler._running
        
        # 检查规则缓存
        cache_info = alarm_engine.get_cache_info()
        cache_valid = cache_info["cache_time"] is not None
        
        # 检查数据库连接
        try:
            await AlarmRule.all().count()
            db_connected = True
        except RuntimeError:
            db_connected = False
        
        # 综合健康状态
        healthy = scheduler_running and cache_valid and db_connected
        
        formatter = create_formatter()
        return formatter.success(
            data={
                "healthy": healthy,
                "checks": {
                    "scheduler_running": scheduler_running,
                    "cache_valid": cache_valid,
                    "database_connected": db_connected,
                },
                "timestamp": datetime.now().isoformat(),
            },
            message="健康检查完成"
        )
        
    except HTTPException:
        raise
    except (ValueError, TypeError) as e:
        logger.warning(f"健康检查失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"健康检查失败: {str(e)}")
    except RuntimeError as e:
        logger.error(f"健康检查失败: 运行时错误 - {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="健康检查失败: 运行时异常")

