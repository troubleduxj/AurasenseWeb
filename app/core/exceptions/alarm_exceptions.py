#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报警模块自定义异常类
"""

from fastapi import HTTPException, status


class AlarmException(HTTPException):
    """报警模块基础异常"""

    def __init__(self, detail: str, status_code: int = status.HTTP_400_BAD_REQUEST):
        super().__init__(status_code=status_code, detail=detail)


class AlarmRuleNotFound(AlarmException):
    """报警规则不存在"""

    def __init__(self, rule_id: int):
        super().__init__(detail=f"报警规则不存在: {rule_id}", status_code=status.HTTP_404_NOT_FOUND)


class AlarmRecordNotFound(AlarmException):
    """报警记录不存在"""

    def __init__(self, record_id: int):
        super().__init__(detail=f"报警记录不存在: {record_id}", status_code=status.HTTP_404_NOT_FOUND)


class AlarmRuleValidationError(AlarmException):
    """报警规则验证错误"""

    def __init__(self, detail: str):
        super().__init__(detail=f"规则验证失败: {detail}", status_code=status.HTTP_422_UNPROCESSABLE_ENTITY)


class AlarmRuleAlreadyExists(AlarmException):
    """报警规则已存在"""

    def __init__(self, rule_code: str):
        super().__init__(detail=f"报警规则代码已存在: {rule_code}", status_code=status.HTTP_409_CONFLICT)


class AlarmProcessingError(AlarmException):
    """报警处理错误"""

    def __init__(self, detail: str = "报警处理失败"):
        super().__init__(detail=detail, status_code=status.HTTP_500_INTERNAL_SERVER_ERROR)


class AlarmPermissionDenied(AlarmException):
    """报警权限不足"""

    def __init__(self, detail: str = "无权操作此报警"):
        super().__init__(detail=detail, status_code=status.HTTP_403_FORBIDDEN)
