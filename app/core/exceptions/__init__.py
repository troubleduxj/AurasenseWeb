#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
核心异常模块
"""

from .alarm_exceptions import (
    AlarmException,
    AlarmRuleNotFound,
    AlarmRecordNotFound,
    AlarmRuleValidationError,
    AlarmRuleAlreadyExists,
    AlarmProcessingError,
    AlarmPermissionDenied,
)

__all__ = [
    "AlarmException",
    "AlarmRuleNotFound",
    "AlarmRecordNotFound",
    "AlarmRuleValidationError",
    "AlarmRuleAlreadyExists",
    "AlarmProcessingError",
    "AlarmPermissionDenied",
]
