#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
API异常处理工具模块
提供标准化的API异常处理装饰器和辅助函数
"""

import functools
import logging
from typing import Callable, Optional, Type, Union, Tuple
from fastapi import Request
from tortoise.exceptions import DoesNotExist, IntegrityError
from fastapi.exceptions import HTTPException

from app.core.response_formatter_v2 import create_formatter
from app.log import logger


# 定义需要特殊处理的异常类型
DB_EXCEPTIONS = (DoesNotExist, IntegrityError)
HTTP_EXCEPTIONS = (HTTPException,)
VALIDATION_EXCEPTIONS = (ValueError, TypeError)


def handle_api_exceptions(
    operation_name: str = "操作",
    request_param: str = "request",
    log_level: str = "error",
    re_raise: Tuple[Type[Exception], ...] = (HTTPException,),
    custom_handlers: Optional[dict] = None,
):
    """
    API异常处理装饰器

    Args:
        operation_name: 操作名称，用于错误消息
        request_param: request参数名称
        log_level: 日志级别 (debug, info, warning, error)
        re_raise: 需要重新抛出的异常类型元组
        custom_handlers: 自定义异常处理器字典 {ExceptionType: handler_func}

    Usage:
        @handle_api_exceptions(operation_name="获取设备列表")
        async def get_devices(request: Request, ...):
            ...
    """

    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        async def wrapper(*args, **kwargs):
            # 获取request对象
            request = kwargs.get(request_param)
            if request is None and args:
                # 尝试从位置参数中获取
                for arg in args:
                    if isinstance(arg, Request):
                        request = arg
                        break

            formatter = create_formatter(request) if request else create_formatter()

            try:
                return await func(*args, **kwargs)

            except re_raise:
                # 重新抛出指定的异常（如HTTPException）
                raise

            except DoesNotExist as e:
                # 数据库记录不存在
                logger.warning(f"{operation_name}失败: 资源不存在 - {str(e)}")
                return formatter.not_found(message=f"{operation_name}失败: 请求的资源不存在")

            except IntegrityError as e:
                # 数据库完整性错误
                logger.warning(f"{operation_name}失败: 数据完整性错误 - {str(e)}")
                return formatter.bad_request(message=f"{operation_name}失败: 数据完整性约束冲突")

            except (ValueError, TypeError) as e:
                # 输入验证错误
                logger.warning(f"{operation_name}失败: 输入验证错误 - {str(e)}")
                return formatter.bad_request(message=f"{operation_name}失败: {str(e)}")

            except Exception as e:
                # 记录未预期的异常
                log_func = getattr(logger, log_level, logger.error)
                log_func(f"{operation_name}失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)

                # 返回通用错误响应
                return formatter.internal_error(message=f"{operation_name}失败: 系统错误，请稍后重试")

        return wrapper

    return decorator


def create_error_response(
    formatter, exception: Exception, operation_name: str = "操作", default_message: Optional[str] = None
):
    """
    根据异常类型创建标准化的错误响应

    Args:
        formatter: ResponseFormatter实例
        exception: 捕获的异常
        operation_name: 操作名称
        default_message: 默认错误消息

    Returns:
        格式化的错误响应
    """
    if isinstance(exception, DoesNotExist):
        return formatter.not_found(message=f"{operation_name}失败: 请求的资源不存在")

    elif isinstance(exception, IntegrityError):
        return formatter.bad_request(message=f"{operation_name}失败: 数据完整性约束冲突")

    elif isinstance(exception, (ValueError, TypeError)):
        return formatter.bad_request(message=f"{operation_name}失败: {str(exception)}")

    else:
        message = default_message or f"{operation_name}失败: 系统错误，请稍后重试"
        return formatter.internal_error(message=message)


class APIExceptionHandler:
    """API异常处理器上下文管理器"""

    def __init__(self, request: Optional[Request] = None, operation_name: str = "操作", log_level: str = "error"):
        self.request = request
        self.operation_name = operation_name
        self.log_level = log_level
        self.formatter = create_formatter(request) if request else create_formatter()
        self.exception = None

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_val is None:
            return True

        # 处理特定异常
        if isinstance(exc_val, HTTPException):
            return False  # 不处理，重新抛出

        if isinstance(exc_val, DoesNotExist):
            self.result = self.formatter.not_found(message=f"{self.operation_name}失败: 请求的资源不存在")
            logger.warning(f"{self.operation_name}失败: 资源不存在")
            return True

        if isinstance(exc_val, IntegrityError):
            self.result = self.formatter.bad_request(message=f"{self.operation_name}失败: 数据完整性约束冲突")
            logger.warning(f"{self.operation_name}失败: 数据完整性错误")
            return True

        if isinstance(exc_val, (ValueError, TypeError)):
            self.result = self.formatter.bad_request(message=f"{self.operation_name}失败: {str(exc_val)}")
            logger.warning(f"{self.operation_name}失败: 输入验证错误 - {str(exc_val)}")
            return True

        # 记录未预期的异常
        log_func = getattr(logger, self.log_level, logger.error)
        log_func(f"{self.operation_name}失败: 未预期的错误 - {type(exc_val).__name__}: {str(exc_val)}", exc_info=True)

        self.result = self.formatter.internal_error(message=f"{self.operation_name}失败: 系统错误，请稍后重试")
        return True


# 快捷装饰器定义
def safe_api_call(operation_name: str):
    """简化版的API异常处理装饰器"""
    return handle_api_exceptions(operation_name=operation_name)


# 导出
db_exceptions = DB_EXCEPTIONS
http_exceptions = HTTP_EXCEPTIONS
validation_exceptions = VALIDATION_EXCEPTIONS
