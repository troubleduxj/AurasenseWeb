#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
报警规则管理 API v2
提供报警规则的CRUD操作
"""

from typing import Optional, List
from datetime import datetime

from fastapi import APIRouter, Query, HTTPException, Depends
from pydantic import BaseModel, Field
from tortoise.exceptions import DoesNotExist, IntegrityError

from app.models.alarm import AlarmRule, AlarmRecord
from app.models.device import DeviceField, DeviceType
from app.core.dependency import DependAuthPermission
from app.core.response_formatter_v2 import create_formatter
from app.core.pagination import get_pagination_params, create_pagination_response
from app.log import logger

router = APIRouter(tags=["报警规则管理"], dependencies=[DependAuthPermission])


# =====================================================
# Pydantic 模型
# =====================================================


class ThresholdConfig(BaseModel):
    """阈值配置"""

    type: str = Field("range", description="阈值类型: range/upper/lower/change_rate")
    warning: Optional[dict] = Field(None, description="警告阈值")
    critical: Optional[dict] = Field(None, description="严重阈值")
    emergency: Optional[dict] = Field(None, description="紧急阈值")


class TriggerCondition(BaseModel):
    """触发条件"""

    consecutive_count: int = Field(1, description="连续触发次数")
    duration_seconds: Optional[int] = Field(None, description="持续时间(秒)")
    check_interval: Optional[int] = Field(10, description="检测间隔(秒)")


class AlarmRuleCreate(BaseModel):
    """创建报警规则"""

    rule_name: str = Field(..., description="规则名称")
    rule_code: str = Field(..., description="规则代码")
    description: Optional[str] = Field(None, description="规则描述")
    device_type_code: str = Field(..., description="设备类型代码")
    device_code: Optional[str] = Field(None, description="关联设备编码，为空则为通用规则")
    field_code: str = Field(..., description="监测字段代码")
    field_name: Optional[str] = Field(None, description="字段名称")
    threshold_config: dict = Field(..., description="阈值配置")
    trigger_condition: Optional[dict] = Field(None, description="触发条件")
    trigger_config: Optional[dict] = Field(None, description="高级触发配置")
    alarm_level: str = Field("warning", description="默认报警级别")
    notification_config: Optional[dict] = Field(None, description="通知配置")
    is_enabled: bool = Field(True, description="是否启用")
    priority: int = Field(0, description="优先级")


class AlarmRuleUpdate(BaseModel):
    """更新报警规则"""

    rule_name: Optional[str] = None
    description: Optional[str] = None
    device_code: Optional[str] = None
    field_code: Optional[str] = None
    field_name: Optional[str] = None
    threshold_config: Optional[dict] = None
    trigger_condition: Optional[dict] = None
    trigger_config: Optional[dict] = None
    alarm_level: Optional[str] = None
    notification_config: Optional[dict] = None
    is_enabled: Optional[bool] = None
    priority: Optional[int] = None


# =====================================================
# API 路由
# =====================================================
async def _sync_device_field_alarm_flag(device_type_code: str, field_code: str) -> None:
    """
    根据当前启用的报警规则，同步设备字段的 is_alarm_enabled 标记。

    业务语义：
    - 只要某设备类型下某监测字段存在“启用”的报警规则，则认为该字段需要参与报警监测，
      对应 DeviceField.is_alarm_enabled = True；
    - 如果该字段下已不存在任何启用的规则，则重置为 False。
    """
    if not device_type_code or not field_code:
        return

    # 检查是否仍有启用中的规则
    has_enabled = await AlarmRule.filter(
        device_type_code=device_type_code,
        field_code=field_code,
        is_enabled=True,
    ).exists()

    # 同步到字段定义表
    await DeviceField.filter(
        device_type_code=device_type_code,
        field_code=field_code,
    ).update(is_alarm_enabled=has_enabled)


@router.get("", summary="获取报警规则列表")
async def get_alarm_rules(
    device_type_code: Optional[str] = Query(None, description="设备类型代码"),
    device_code: Optional[str] = Query(None, description="设备编码"),
    field_code: Optional[str] = Query(None, description="字段代码"),
    is_enabled: Optional[bool] = Query(None, description="是否启用"),
    is_template: Optional[bool] = Query(None, description="是否为模板规则(通用规则)"),
    search: Optional[str] = Query(None, description="搜索关键词"),
    pagination: dict = Depends(get_pagination_params),
):
    """获取报警规则列表"""
    try:
        query = AlarmRule.all()

        if device_type_code:
            query = query.filter(device_type_code=device_type_code)
        if device_code:
            query = query.filter(device_code=device_code)
        if field_code:
            query = query.filter(field_code=field_code)
        if is_enabled is not None:
            query = query.filter(is_enabled=is_enabled)
        if is_template is not None:
            if is_template:
                query = query.filter(device_code__isnull=True)
            else:
                query = query.filter(device_code__isnull=False)
        if search:
            query = query.filter(rule_name__icontains=search)

        total = await query.count()
        rules = await query.offset(pagination["offset"]).limit(pagination["limit"]).order_by("-priority", "-created_at")

        # 转换为字典列表
        items = []
        for rule in rules:
            items.append(
                {
                    "id": rule.id,
                    "rule_name": rule.rule_name,
                    "rule_code": rule.rule_code,
                    "description": rule.description,
                    "device_type_code": rule.device_type_code,
                    "device_code": rule.device_code,
                    "field_code": rule.field_code,
                    "field_name": rule.field_name,
                    "threshold_config": rule.threshold_config,
                    "trigger_condition": rule.trigger_condition,
                    "trigger_config": rule.trigger_config,
                    "alarm_level": rule.alarm_level,
                    "notification_config": rule.notification_config,
                    "is_enabled": rule.is_enabled,
                    "priority": rule.priority,
                    "created_at": rule.created_at.isoformat() if rule.created_at else None,
                    "updated_at": rule.updated_at.isoformat() if rule.updated_at else None,
                }
            )

        paginated = create_pagination_response(
            data=items, total=total, page=pagination["page"], page_size=pagination["page_size"]
        )

        formatter = create_formatter()
        return formatter.success(data=paginated, message=f"获取报警规则列表成功，共{total}条")

    except DoesNotExist:
        logger.warning("获取报警规则列表失败: 资源不存在")
        formatter = create_formatter()
        return formatter.not_found(message="获取报警规则列表失败: 请求的资源不存在")
    except IntegrityError as e:
        logger.warning(f"获取报警规则列表失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取报警规则列表失败: 数据冲突 - {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"获取报警规则列表失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取报警规则列表失败: {str(e)}")
    except Exception as e:
        logger.error(f"获取报警规则列表失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="获取报警规则列表失败: 系统错误，请稍后重试")


@router.get("/device-types", summary="获取可配置的设备类型列表")
async def get_device_types_for_rules():
    """获取可配置报警规则的设备类型列表"""
    try:
        # 从设备类型表获取
        device_types = await DeviceType.filter(is_active=True).all()

        items = [
            {"type_code": dt.type_code, "type_name": dt.type_name, "description": dt.description} for dt in device_types
        ]

        formatter = create_formatter()
        return formatter.success(data=items, message="获取设备类型列表成功")

    except DoesNotExist:
        logger.warning("获取设备类型列表失败: 资源不存在")
        formatter = create_formatter()
        return formatter.not_found(message="获取设备类型列表失败: 请求的资源不存在")
    except IntegrityError as e:
        logger.warning(f"获取设备类型列表失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取设备类型列表失败: 数据冲突 - {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"获取设备类型列表失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取设备类型列表失败: {str(e)}")
    except Exception as e:
        logger.error(f"获取设备类型列表失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="获取设备类型列表失败: 系统错误，请稍后重试")


@router.get("/fields/{device_type_code}", summary="获取设备类型的可监测字段")
async def get_fields_for_device_type(device_type_code: str):
    """获取指定设备类型的可监测字段列表"""
    try:
        fields = await DeviceField.filter(
            device_type_code=device_type_code,
            is_active=True,
            # is_monitoring_key=True, # 旧逻辑：仅监控字段
            # is_alarm_enabled=True     # 新逻辑：仅允许报警的字段 -> 暂时移除此限制，防止列表为空
        ).order_by("sort_order")

        items = [
            {
                "id": f.id,
                "field_code": f.field_code,
                "field_name": f.field_name,
                "field_type": f.field_type,
                "unit": f.unit,
                "data_range": f.data_range,
                "alarm_threshold": f.alarm_threshold,
                "is_monitoring_key": f.is_monitoring_key,  # 返回此标志供前端参考
            }
            for f in fields
        ]

        formatter = create_formatter()
        return formatter.success(data=items, message="获取字段列表成功")

    except DoesNotExist:
        logger.warning(f"获取字段列表失败: 资源不存在 (device_type_code={device_type_code})")
        formatter = create_formatter()
        return formatter.not_found(message="获取字段列表失败: 请求的资源不存在")
    except IntegrityError as e:
        logger.warning(f"获取字段列表失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取字段列表失败: 数据冲突 - {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"获取字段列表失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取字段列表失败: {str(e)}")
    except Exception as e:
        logger.error(f"获取字段列表失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.error(message="获取字段列表失败")


@router.get("/{rule_id}", summary="获取报警规则详情")
async def get_alarm_rule(rule_id: int):
    """获取报警规则详情"""
    try:
        rule = await AlarmRule.get_or_none(id=rule_id)
        if not rule:
            formatter = create_formatter()
            return formatter.error(message="报警规则不存在", code=404)

        data = {
            "id": rule.id,
            "rule_name": rule.rule_name,
            "rule_code": rule.rule_code,
            "description": rule.description,
            "device_type_code": rule.device_type_code,
            "device_code": rule.device_code,
            "field_code": rule.field_code,
            "field_name": rule.field_name,
            "threshold_config": rule.threshold_config,
            "trigger_condition": rule.trigger_condition,
            "trigger_config": rule.trigger_config,
            "alarm_level": rule.alarm_level,
            "notification_config": rule.notification_config,
            "is_enabled": rule.is_enabled,
            "priority": rule.priority,
            "created_at": rule.created_at.isoformat() if rule.created_at else None,
            "updated_at": rule.updated_at.isoformat() if rule.updated_at else None,
        }

        formatter = create_formatter()
        return formatter.success(data=data, message="获取报警规则详情成功")

    except DoesNotExist:
        logger.warning(f"获取报警规则详情失败: 报警规则不存在 (id={rule_id})")
        formatter = create_formatter()
        return formatter.not_found(message="获取报警规则详情失败: 报警规则不存在")
    except IntegrityError as e:
        logger.warning(f"获取报警规则详情失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取报警规则详情失败: 数据冲突 - {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"获取报警规则详情失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"获取报警规则详情失败: {str(e)}")
    except Exception as e:
        logger.error(f"获取报警规则详情失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="获取报警规则详情失败: 系统错误，请稍后重试")


@router.post("", summary="创建报警规则")
async def create_alarm_rule(rule_data: AlarmRuleCreate):
    """创建报警规则"""
    try:
        # 打印接收到的数据用于调试
        logger.info(f"接收到创建报警规则请求: {rule_data.model_dump()}")

        # 检查规则代码是否已存在
        existing = await AlarmRule.get_or_none(rule_code=rule_data.rule_code)
        if existing:
            logger.warning(f"规则代码已存在: {rule_data.rule_code}")
            formatter = create_formatter()
            return formatter.error(message=f"规则代码 {rule_data.rule_code} 已存在", code=400)

        # 创建规则（手动设置时间字段为naive datetime以匹配数据库）
        now = datetime.now()
        if now.tzinfo is not None:
            now = now.replace(tzinfo=None)

        rule = await AlarmRule.create(
            rule_name=rule_data.rule_name,
            rule_code=rule_data.rule_code,
            description=rule_data.description,
            device_type_code=rule_data.device_type_code,
            device_code=rule_data.device_code,
            field_code=rule_data.field_code,
            field_name=rule_data.field_name,
            threshold_config=rule_data.threshold_config,
            trigger_condition=rule_data.trigger_condition or {"consecutive_count": 1},
            trigger_config=rule_data.trigger_config,
            alarm_level=rule_data.alarm_level,
            notification_config=rule_data.notification_config or {"channels": ["websocket"]},
            is_enabled=rule_data.is_enabled,
            priority=rule_data.priority,
            created_at=now,
            updated_at=now,
        )

        logger.info(f"创建报警规则成功: {rule.rule_code}")

        # 同步该字段的 is_alarm_enabled 标记
        await _sync_device_field_alarm_flag(
            device_type_code=rule.device_type_code,
            field_code=rule.field_code,
        )

        formatter = create_formatter()
        return formatter.success(data={"id": rule.id, "rule_code": rule.rule_code}, message="创建报警规则成功")

    except DoesNotExist:
        logger.warning("创建报警规则失败: 资源不存在")
        formatter = create_formatter()
        return formatter.not_found(message="创建报警规则失败: 请求的资源不存在")
    except IntegrityError as e:
        logger.warning(f"创建报警规则失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"创建报警规则失败: 数据冲突 - {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"创建报警规则失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"创建报警规则失败: {str(e)}")
    except Exception as e:
        logger.error(f"创建报警规则失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="创建报警规则失败: 系统错误，请稍后重试")


@router.put("/{rule_id}", summary="更新报警规则")
async def update_alarm_rule(rule_id: int, rule_data: AlarmRuleUpdate):
    """更新报警规则"""
    try:
        rule = await AlarmRule.get_or_none(id=rule_id)
        if not rule:
            formatter = create_formatter()
            return formatter.error(message="报警规则不存在", code=404)

        # 记录更新前的关键信息，用于后续同步字段标记
        old_device_type_code = rule.device_type_code
        old_field_code = rule.field_code
        old_is_enabled = rule.is_enabled

        # 更新字段
        update_data = rule_data.model_dump(exclude_unset=True)
        for key, value in update_data.items():
            setattr(rule, key, value)

        # 使用naive datetime
        now = datetime.now()
        if now.tzinfo is not None:
            now = now.replace(tzinfo=None)
        rule.updated_at = now
        await rule.save()

        logger.info(f"更新报警规则成功: {rule.rule_code}")

        # 如果设备类型 / 字段 / 启用状态发生变化，需要分别同步旧字段和新字段的 is_alarm_enabled
        if (
            old_device_type_code != rule.device_type_code
            or old_field_code != rule.field_code
            or old_is_enabled != rule.is_enabled
        ):
            # 同步旧字段
            await _sync_device_field_alarm_flag(
                device_type_code=old_device_type_code,
                field_code=old_field_code,
            )

        # 同步新字段
        await _sync_device_field_alarm_flag(
            device_type_code=rule.device_type_code,
            field_code=rule.field_code,
        )

        formatter = create_formatter()
        return formatter.success(data={"id": rule.id}, message="更新报警规则成功")

    except DoesNotExist:
        logger.warning(f"更新报警规则失败: 报警规则不存在 (id={rule_id})")
        formatter = create_formatter()
        return formatter.not_found(message="更新报警规则失败: 报警规则不存在")
    except IntegrityError as e:
        logger.warning(f"更新报警规则失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"更新报警规则失败: 数据冲突 - {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"更新报警规则失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"更新报警规则失败: {str(e)}")
    except Exception as e:
        logger.error(f"更新报警规则失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="更新报警规则失败: 系统错误，请稍后重试")


@router.delete("/{rule_id}", summary="删除报警规则")
async def delete_alarm_rule(rule_id: int):
    """删除报警规则"""
    try:
        rule = await AlarmRule.get_or_none(id=rule_id)
        if not rule:
            formatter = create_formatter()
            return formatter.not_found(message="删除报警规则失败: 报警规则不存在")

        rule_code = rule.rule_code
        device_type_code = rule.device_type_code
        field_code = rule.field_code

        await rule.delete()

        logger.info(f"删除报警规则成功: {rule_code}")

        # 规则删除后，同步该字段的 is_alarm_enabled 标记
        await _sync_device_field_alarm_flag(
            device_type_code=device_type_code,
            field_code=field_code,
        )

        formatter = create_formatter()
        return formatter.success(message="删除报警规则成功")

    except DoesNotExist:
        logger.warning(f"删除报警规则失败: 报警规则不存在 (id={rule_id})")
        formatter = create_formatter()
        return formatter.not_found(message="删除报警规则失败: 报警规则不存在")
    except IntegrityError as e:
        logger.warning(f"删除报警规则失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"删除报警规则失败: 数据冲突 - {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"删除报警规则失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"删除报警规则失败: {str(e)}")
    except Exception as e:
        logger.error(f"删除报警规则失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="删除报警规则失败: 系统错误，请稍后重试")


@router.put("/{rule_id}/toggle", summary="启用/禁用报警规则")
async def toggle_alarm_rule(rule_id: int):
    """切换报警规则的启用状态"""
    try:
        rule = await AlarmRule.get_or_none(id=rule_id)
        if not rule:
            formatter = create_formatter()
            return formatter.not_found(message="切换报警规则状态失败: 报警规则不存在")

        rule.is_enabled = not rule.is_enabled
        # 使用naive datetime
        now = datetime.now()
        if now.tzinfo is not None:
            now = now.replace(tzinfo=None)
        rule.updated_at = now
        await rule.save()

        status = "启用" if rule.is_enabled else "禁用"
        logger.info(f"报警规则 {rule.rule_code} 已{status}")

        # 同步该字段的 is_alarm_enabled 标记
        await _sync_device_field_alarm_flag(
            device_type_code=rule.device_type_code,
            field_code=rule.field_code,
        )

        formatter = create_formatter()
        return formatter.success(data={"id": rule.id, "is_enabled": rule.is_enabled}, message=f"报警规则已{status}")

    except DoesNotExist:
        logger.warning(f"切换报警规则状态失败: 报警规则不存在 (id={rule_id})")
        formatter = create_formatter()
        return formatter.not_found(message="切换报警规则状态失败: 报警规则不存在")
    except IntegrityError as e:
        logger.warning(f"切换报警规则状态失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"切换报警规则状态失败: 数据冲突 - {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"切换报警规则状态失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"切换报警规则状态失败: {str(e)}")
    except Exception as e:
        logger.error(f"切换报警规则状态失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="切换报警规则状态失败: 系统错误，请稍后重试")


@router.post("/{rule_id}/test", summary="测试报警规则")
async def test_alarm_rule(rule_id: int, test_value: float = Query(..., description="测试值")):
    """测试报警规则是否会触发"""
    try:
        rule = await AlarmRule.get_or_none(id=rule_id)
        if not rule:
            formatter = create_formatter()
            return formatter.not_found(message="测试报警规则失败: 报警规则不存在")

        # 检测阈值
        result = check_threshold(rule.threshold_config, test_value)

        formatter = create_formatter()
        return formatter.success(
            data={
                "rule_code": rule.rule_code,
                "test_value": test_value,
                "threshold_config": rule.threshold_config,
                "triggered": result["triggered"],
                "level": result["level"],
                "message": result["message"],
            },
            message="测试完成",
        )

    except DoesNotExist:
        logger.warning(f"测试报警规则失败: 报警规则不存在 (id={rule_id})")
        formatter = create_formatter()
        return formatter.not_found(message="测试报警规则失败: 报警规则不存在")
    except IntegrityError as e:
        logger.warning(f"测试报警规则失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"测试报警规则失败: 数据冲突 - {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"测试报警规则失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"测试报警规则失败: {str(e)}")
    except Exception as e:
        logger.error(f"测试报警规则失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="测试报警规则失败: 系统错误，请稍后重试")


@router.post("/{rule_id}/test-with-data", summary="使用实际设备数据测试报警规则")
async def test_rule_with_data(rule_id: int):
    """使用设备的实际数据测试报警规则，如果触发则创建报警记录"""
    try:
        import json
        from app.models.device import DeviceInfo
        from app.services.alarm_detection import check_and_trigger_alarms
        from app.core.tdengine_connector import TDengineConnector
        from app.settings.config import TDengineCredentials

        # 1. 获取报警规则
        rule = await AlarmRule.get_or_none(id=rule_id)
        if not rule:
            formatter = create_formatter()
            return formatter.error(message="报警规则不存在", code=404)

        if not rule.device_code:
            formatter = create_formatter()
            return formatter.error(message="该规则是模板规则，请指定具体设备", code=400)

        # 2. 获取设备信息
        device = await DeviceInfo.get_or_none(device_code=rule.device_code)
        if not device:
            formatter = create_formatter()
            return formatter.error(message=f"设备 {rule.device_code} 不存在", code=404)

        # 3. 从TDengine获取最新数据
        tdengine_creds = TDengineCredentials()
        td_connector = TDengineConnector(
            host=tdengine_creds.host,
            port=tdengine_creds.port,
            user=tdengine_creds.user,
            password=tdengine_creds.password,
            database=tdengine_creds.database,
        )

        # 获取设备类型的超级表名
        device_type_obj = await DeviceType.get_or_none(type_code=device.device_type)
        if not device_type_obj or not device_type_obj.tdengine_stable_name:
            await td_connector.close()
            formatter = create_formatter()
            return formatter.error(message=f"设备类型 {device.device_type} 配置不完整", code=400)

        super_table = device_type_obj.tdengine_stable_name

        # 查询最新数据
        query_sql = f"SELECT LAST_ROW(*) FROM `{super_table}` WHERE device_code = '{rule.device_code}'"
        logger.info(f"测试规则 {rule_id}，查询设备最新数据: {query_sql}")

        result = await td_connector.execute_sql(query_sql, target_db=tdengine_creds.database)
        await td_connector.close()

        if not result or not result.get("data") or not result.get("column_meta"):
            formatter = create_formatter()
            return formatter.error(message=f"设备 {rule.device_code} 没有实时数据", code=404)

        # 解析数据
        columns = [col[0] for col in result["column_meta"]]
        row = result["data"][0]
        data = {}
        for i, col in enumerate(columns):
            if col.startswith("last_row("):
                field_name = col[9:-1]  # 去掉 last_row() 包装
                data[field_name] = row[i]
            else:
                data[col] = row[i]

        logger.info(f"设备 {rule.device_code} 的数据: {data}")

        # 4. 获取监测字段的当前值
        current_value = data.get(rule.field_code)
        if current_value is None:
            formatter = create_formatter()
            return formatter.error(message=f"设备数据中没有字段 {rule.field_code}", code=400)

        # 5. 检测阈值
        check_result = check_threshold(rule.threshold_config, float(current_value))
        logger.info(f"阈值检测结果: {check_result}")

        # 6. 如果触发报警，创建报警记录
        alarm_record = None
        triggered_level = check_result.get("level") or rule.alarm_level

        if check_result["triggered"]:
            # 生成简短的报警代码（确保不超过50字符）
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            alarm_code = f"TEST_{timestamp}"  # 格式: TEST_20260303213329 (19字符)

            # 生成报警标题
            alarm_title = f"{device.device_name} {rule.field_name or rule.field_code}异常"

            logger.info(f"准备创建报警记录: alarm_code={alarm_code}, alarm_title={alarm_title}")
            logger.info(f"triggered_level={triggered_level}, threshold_config={rule.threshold_config}")
            logger.info(f"threshold_value={rule.threshold_config.get(triggered_level, {})}")

            try:
                # 使用 SQL 直接插入，使用 datetime 对象
                from tortoise import connections

                conn = connections.get("default")

                # 使用 naive datetime
                now = datetime.now()
                if now.tzinfo is not None:
                    now = now.replace(tzinfo=None)

                threshold_json = json.dumps(rule.threshold_config.get(triggered_level, {}))

                sql = """
                INSERT INTO t_alarm_record 
                (rule_id, device_code, device_name, device_type_code, alarm_code, alarm_level, 
                 alarm_title, alarm_content, field_code, field_name, trigger_value, threshold_value,
                 triggered_at, status, trigger_count, notification_sent, created_at, updated_at)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13, $14, $15, $16, $17, $18)
                RETURNING id
                """

                result = await conn.execute_query_dict(
                    sql,
                    [
                        rule.id,
                        rule.device_code,
                        device.device_name,
                        rule.device_type_code,
                        alarm_code,
                        triggered_level,
                        alarm_title,
                        f"{rule.field_name or rule.field_code} {check_result['message']}，当前值: {current_value}",
                        rule.field_code,
                        rule.field_name or rule.field_code,
                        float(current_value),
                        threshold_json,
                        now,
                        "active",
                        1,
                        False,
                        now,
                        now,
                    ],
                )

                alarm_record_id = result[0]["id"] if result else None
                logger.info(f"测试触发报警，创建报警记录成功: {alarm_record_id}")

                # 创建一个简单的对象来返回
                class AlarmRecordStub:
                    def __init__(self, id):
                        self.id = id

                alarm_record = AlarmRecordStub(alarm_record_id)

            except DoesNotExist:
                logger.warning("创建报警记录失败: 资源不存在")
                raise
            except IntegrityError as e:
                logger.warning(f"创建报警记录失败: 数据完整性错误 - {str(e)}")
                raise
            except (ValueError, TypeError) as e:
                logger.warning(f"创建报警记录失败: 输入验证错误 - {str(e)}")
                raise
            except Exception as create_error:
                logger.error(
                    "创建报警记录失败: 未预期的错误 - {}: {}",
                    type(create_error).__name__,
                    str(create_error),
                    exc_info=True,
                )
                raise

        formatter = create_formatter()
        return formatter.success(
            data={
                "rule_id": rule.id,
                "rule_name": rule.rule_name,
                "device_code": rule.device_code,
                "field_code": rule.field_code,
                "current_value": current_value,
                "threshold_value": rule.threshold_config.get(triggered_level, {}),
                "triggered": check_result["triggered"],
                "level": triggered_level,
                "message": check_result["message"],
                "alarm_record_id": alarm_record.id if alarm_record else None,
            },
            message="测试完成" + (f"，已创建报警记录 #{alarm_record.id}" if alarm_record else "，未触发报警"),
        )

    except DoesNotExist:
        logger.warning(f"测试报警规则失败: 资源不存在")
        formatter = create_formatter()
        return formatter.not_found(message="测试报警规则失败: 请求的资源不存在")
    except IntegrityError as e:
        logger.warning(f"测试报警规则失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"测试报警规则失败: 数据冲突 - {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"测试报警规则失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"测试报警规则失败: {str(e)}")
    except Exception as e:
        logger.error(f"测试报警规则失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="测试报警规则失败: 系统错误，请稍后重试")


@router.post("/check-device", summary="手动触发设备报警检测")
async def check_device_alarms(
    device_code: str = Query(..., description="设备编码"),
):
    """手动触发指定设备的报警检测（用于测试）"""
    try:
        from app.models.device import DeviceInfo
        from app.services.alarm_detection import check_and_trigger_alarms
        from app.core.tdengine_connector import TDengineConnector
        from app.settings.config import TDengineCredentials

        # 1. 获取设备信息
        device = await DeviceInfo.get_or_none(device_code=device_code)
        if not device:
            formatter = create_formatter()
            return formatter.not_found(message=f"设备 {device_code} 不存在")

        # 2. 从TDengine获取最新数据
        tdengine_creds = TDengineCredentials()
        td_connector = TDengineConnector(
            host=tdengine_creds.host,
            port=tdengine_creds.port,
            user=tdengine_creds.user,
            password=tdengine_creds.password,
            database=tdengine_creds.database,
        )

        # 获取设备类型的超级表名
        device_type_obj = await DeviceType.get_or_none(type_code=device.device_type)
        if not device_type_obj or not device_type_obj.tdengine_stable_name:
            await td_connector.close()
            formatter = create_formatter()
            return formatter.error(message=f"设备类型 {device.device_type} 配置不完整", code=400)

        super_table = device_type_obj.tdengine_stable_name

        # 查询最新数据
        query_sql = f"SELECT LAST_ROW(*) FROM `{super_table}` WHERE device_code = '{device_code}'"
        logger.info(f"查询设备最新数据: {query_sql}")

        result = await td_connector.execute_sql(query_sql, target_db=tdengine_creds.database)
        await td_connector.close()

        if not result or not result.get("data") or not result.get("column_meta"):
            formatter = create_formatter()
            return formatter.error(message=f"设备 {device_code} 没有实时数据", code=404)

        # 解析数据
        columns = [col[0] for col in result["column_meta"]]
        row = result["data"][0]
        data = {}
        for i, col in enumerate(columns):
            if col.startswith("last_row("):
                field_name = col[9:-1]  # 去掉 last_row() 包装
                data[field_name] = row[i]
            else:
                data[col] = row[i]

        logger.info(f"设备 {device_code} 的数据: {data}")

        # 3. 触发报警检测
        triggered_alarms = await check_and_trigger_alarms(
            device_code=device.device_code,
            device_name=device.device_name,
            device_type_code=device.device_type,
            data=data,
        )

        formatter = create_formatter()
        return formatter.success(
            data={
                "device_code": device_code,
                "device_name": device.device_name,
                "device_type": device.device_type,
                "data": data,
                "triggered_alarms": triggered_alarms,
                "alarm_count": len(triggered_alarms),
            },
            message=f"报警检测完成，触发 {len(triggered_alarms)} 条报警",
        )

    except DoesNotExist:
        logger.warning(f"手动触发报警检测失败: 资源不存在")
        formatter = create_formatter()
        return formatter.not_found(message="手动触发报警检测失败: 请求的资源不存在")
    except IntegrityError as e:
        logger.warning(f"手动触发报警检测失败: 数据完整性错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"手动触发报警检测失败: 数据冲突 - {str(e)}")
    except (ValueError, TypeError) as e:
        logger.warning(f"手动触发报警检测失败: 输入验证错误 - {str(e)}")
        formatter = create_formatter()
        return formatter.bad_request(message=f"手动触发报警检测失败: {str(e)}")
    except Exception as e:
        logger.error(f"手动触发报警检测失败: 未预期的错误 - {type(e).__name__}: {str(e)}", exc_info=True)
        formatter = create_formatter()
        return formatter.internal_error(message="手动触发报警检测失败: 系统错误，请稍后重试")


def check_threshold(config: dict, value: float) -> dict:
    """检测阈值"""
    threshold_type = config.get("type", "range")

    # 按严重程度从高到低检查
    for level in ["emergency", "critical", "warning"]:
        if level not in config:
            continue

        threshold = config[level]
        triggered = False
        message = ""

        if threshold_type == "range":
            min_val = threshold.get("min")
            max_val = threshold.get("max")
            if min_val is not None and value < min_val:
                triggered = True
                message = f"低于下限 {min_val}"
            elif max_val is not None and value > max_val:
                triggered = True
                message = f"超过上限 {max_val}"

        elif threshold_type == "upper":
            max_val = threshold.get("max")
            if max_val is not None and value > max_val:
                triggered = True
                message = f"超过上限 {max_val}"

        elif threshold_type == "lower":
            min_val = threshold.get("min")
            if min_val is not None and value < min_val:
                triggered = True
                message = f"低于下限 {min_val}"

        if triggered:
            return {"triggered": True, "level": level, "message": message}

    return {"triggered": False, "level": None, "message": "正常"}
