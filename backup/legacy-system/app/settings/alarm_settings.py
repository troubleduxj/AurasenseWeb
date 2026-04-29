#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报警系统配置
集中管理报警相关的配置项
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class AlarmSettings(BaseSettings):
    """报警系统配置类"""

    # 缓存配置
    RULE_CACHE_TTL: int = 300  # 规则缓存时间(秒)
    MAINTENANCE_CACHE_TTL: int = 60  # 维护状态缓存时间(秒)

    # 触发与恢复配置
    AUTO_RECOVERY_THRESHOLD: int = 3  # 自动恢复阈值(连续正常次数)
    DEFAULT_SILENT_PERIOD: int = 300  # 默认静默期(秒)

    # 历史记录配置
    MAX_TRIGGER_HISTORY: int = 100  # 最大触发历史保留数

    # 统计检测配置
    DEFAULT_STAT_WINDOW_MINUTES: int = 5  # 默认统计时间窗口(分钟)

    # 报警升级配置
    DEFAULT_ESCALATION_TIMEOUT_MINUTES: int = 30  # 默认升级超时时间(分钟)

    # 性能配置
    MAX_CONCURRENT_STAT_QUERIES: int = 10  # 最大并发统计查询数

    class Config:
        env_prefix = "ALARM_"  # 环境变量前缀
        case_sensitive = True


@lru_cache()
def get_alarm_settings() -> AlarmSettings:
    """获取报警配置实例（单例）"""
    return AlarmSettings()


# 导出默认配置实例
alarm_settings = get_alarm_settings()
