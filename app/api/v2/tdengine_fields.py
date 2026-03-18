#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
TDengine 字段提取 API
从 TDengine 超级表中自动提取字段信息
"""

import logging
from typing import List, Dict, Any, Optional
from fastapi import APIRouter, Query, Request, Depends, HTTPException

from app.core.dependency import DependAuth
from app.core.response_formatter_v2 import create_formatter
from app.models.device import DeviceType
from app.models.admin import User
from app.core.tdengine_connector import TDengineConnector

logger = logging.getLogger(__name__)

router = APIRouter()


def map_tdengine_type_to_field_type(tdengine_type: str) -> str:
    """将 TDengine 类型映射到字段配置类型"""
    type_mapping = {
        'FLOAT': 'float',
        'DOUBLE': 'float',
        'INT': 'int',
        'BIGINT': 'int',
        'SMALLINT': 'int',
        'TINYINT': 'int',
        'BOOL': 'boolean',
        'NCHAR': 'string',
        'VARCHAR': 'string',
        'BINARY': 'string',
        'TIMESTAMP': 'string',
    }
    return type_mapping.get(tdengine_type.upper(), 'string')


@router.get("/tdengine/stable-fields/{device_type_code}", summary="获取TDengine超级表字段列表")
async def get_stable_fields(
    request: Request,
    device_type_code: str,
    current_user: User = DependAuth
):
    """
    从 TDengine 超级表中提取字段列表
    
    - **device_type_code**: 设备类型代码
    
    返回字段列表，包含：
    - field_code: 字段代码（列名）
    - field_type: 字段类型（映射后的类型）
    - tdengine_type: TDengine 原始类型
    - length: 字段长度
    - note: 字段说明（TAG/普通列）
    """
    try:
        formatter = create_formatter(request)
        
        # 1. 获取设备类型信息
        device_type = await DeviceType.get_or_none(type_code=device_type_code)
        if not device_type:
            return formatter.not_found(f"设备类型不存在: {device_type_code}")
        
        if not device_type.tdengine_stable_name:
            return formatter.bad_request(f"设备类型 {device_type.type_name} 未配置 TDengine 超级表")
        
        # 2. 获取数据源配置
        from app.models.datasource import Datasource
        datasource = None
        if device_type.datasource_code:
            datasource = await Datasource.get_or_none(datasource_code=device_type.datasource_code)
        
        # 3. 连接 TDengine 并查询超级表结构
        try:
            # 如果有数据源配置，使用数据源的数据库；否则使用默认连接
            if datasource and datasource.connection_config:
                config = datasource.connection_config
                connector = TDengineConnector(
                    host=config.get('host'),
                    port=config.get('port', 6041),
                    user=config.get('user', 'root'),
                    password=config.get('password', 'taosdata'),
                    database=config.get('database', 'hlzg_db')
                )
                logger.info(f"使用数据源配置: {datasource.name}, 数据库: {config.get('database')}")
            else:
                connector = TDengineConnector()
                logger.info(f"使用默认TDengine连接, 数据库: {connector.database}")
            
            # 查询超级表结构 - 使用完整的表名（数据库.表名）
            stable_name = device_type.tdengine_stable_name
            logger.info(f"原始超级表名称: {stable_name}")
            
            # 如果表名不包含数据库前缀，添加数据库名
            if '.' not in stable_name:
                stable_name = f"{connector.database}.{stable_name}"
            
            logger.info(f"完整超级表名称: {stable_name}")
            
            # TDengine 对表名大小写敏感
            # 注意：反引号不能包裹 database.table 格式，需要分别处理
            if '.' in stable_name:
                db_name, table_name = stable_name.split('.', 1)
                sql = f"DESCRIBE `{db_name}`.`{table_name}`"
            else:
                sql = f"DESCRIBE `{stable_name}`"
            
            logger.info(f"查询超级表结构 SQL: {sql}")
            
            result = await connector.execute_sql(sql)
            logger.info(f"TDengine 查询结果: {result}")
            
            if not result or 'data' not in result:
                error_msg = f"查询 TDengine 超级表结构失败: {result.get('desc', '未知错误') if result else '无响应'}"
                logger.error(error_msg)
                return formatter.internal_error(error_msg)
            
            rows = result['data']
            
            # 3. 解析字段信息
            fields = []
            for row in rows:
                field_code = row[0]
                tdengine_type = row[1]
                length = row[2]
                note = row[3] if len(row) > 3 else ''
                
                # 判断是否为 TAG 字段
                is_tag = False
                if note:
                    # 处理各种 TAG 标记格式
                    note_str = str(note).strip().upper()
                    if note_str in ['TAG', 'TAGS'] or 'TAG' in note_str:
                        is_tag = True
                
                # 映射字段类型
                field_type = map_tdengine_type_to_field_type(tdengine_type)
                
                # 确定字段分类
                field_category = 'TAG' if is_tag else 'COL'
                
                fields.append({
                    'field_code': field_code,
                    'field_name': field_code,  # 默认使用字段代码作为名称
                    'field_type': field_type,
                    'field_category': field_category,  # 添加字段分类
                    'tdengine_type': tdengine_type,
                    'length': length,
                    'note': note,
                    'is_tag': is_tag,
                    'is_monitoring_key': not is_tag  # TAG 字段通常不作为监控字段
                })
            
            await connector.close()
            
            logger.info(f"成功提取 {device_type.type_name} 的 TDengine 字段: {len(fields)} 个")
            
            return formatter.success(
                data={
                    'device_type_code': device_type_code,
                    'device_type_name': device_type.type_name,
                    'stable_name': device_type.tdengine_stable_name,
                    'fields': fields,
                    'total': len(fields)
                },
                message=f"成功获取 {len(fields)} 个字段"
            )
            
        except Exception as e:
            logger.error(f"查询 TDengine 超级表失败: {str(e)}", exc_info=True)
            return formatter.internal_error(f"查询 TDengine 超级表失败: {str(e)}")
        
    except Exception as e:
        logger.error(f"获取 TDengine 字段失败: {str(e)}", exc_info=True)
        return formatter.internal_error(f"获取字段失败: {str(e)}")


@router.get("/tdengine/field-suggestions/{device_type_code}", summary="获取字段配置建议")
async def get_field_suggestions(
    request: Request,
    device_type_code: str,
    current_user: User = DependAuth
):
    """
    获取字段配置建议
    
    对比已配置的字段和 TDengine 超级表字段，返回：
    - 已配置的字段
    - 未配置的字段（建议配置）
    - 多余的字段（TDengine 中不存在）
    """
    try:
        formatter = create_formatter(request)
        
        from app.models.device import DeviceField
        
        # 1. 获取设备类型信息
        device_type = await DeviceType.get_or_none(type_code=device_type_code)
        if not device_type:
            return formatter.not_found(f"设备类型不存在: {device_type_code}")
        
        if not device_type.tdengine_stable_name:
            return formatter.bad_request(f"设备类型 {device_type.type_name} 未配置 TDengine 超级表")
        
        # 2. 获取已配置的字段
        configured_fields = await DeviceField.filter(
            device_type_code=device_type_code,
            is_active=True
        ).all()
        
        configured_dict = {
            field.field_code: {
                'id': field.id,
                'field_name': field.field_name,
                'field_type': field.field_type,
                'unit': field.unit,
                'is_monitoring_key': field.is_monitoring_key
            }
            for field in configured_fields
        }
        
        # 3. 获取 TDengine 超级表字段
        try:
            connector = TDengineConnector()
            
            # 查询超级表结构 - 使用完整的表名（数据库.表名）
            stable_name = device_type.tdengine_stable_name
            # 如果表名不包含数据库前缀，添加数据库名
            if '.' not in stable_name:
                stable_name = f"{connector.database}.{stable_name}"
            
            # TDengine 对表名大小写敏感，使用反引号包裹表名
            sql = f"DESCRIBE `{stable_name}`"
            logger.info(f"查询超级表结构: {sql}")
            result = await connector.execute_sql(sql)
            
            if not result or 'data' not in result:
                logger.error(f"查询 TDengine 超级表结构失败: {result}")
                return formatter.internal_error(f"查询 TDengine 超级表结构失败: {result.get('desc', '未知错误') if result else '无响应'}")
            
            rows = result['data']
            
            tdengine_fields = {}
            for row in rows:
                field_code = row[0]
                tdengine_type = row[1]
                note = row[3] if len(row) > 3 else ''
                
                # 排除时间戳
                if field_code != 'ts':
                    # -------------------------------------------------
                    # 优化后的字段注释解析逻辑
                    # -------------------------------------------------
                    clean_note = ""
                    is_tag_field = False
                    
                    if note:
                        # 1. 统一转换为字符串
                        if isinstance(note, bytes):
                            try:
                                s_note = note.decode('utf-8', errors='ignore')
                            except:
                                s_note = str(note)
                        else:
                            s_note = str(note)
                        
                        # 2. 清理空白和特殊字符
                        s_note = s_note.strip().replace('\x00', '').replace('\ufeff', '')
                        
                        # 3. 处理 bytes 字符串表示 (例如 "b'TAG'")
                        s_note_upper = s_note.upper()
                        if s_note_upper.startswith("B'") and s_note_upper.endswith("'"):
                             s_note = s_note[2:-1]
                             s_note_upper = s_note.upper()
                        
                        # 4. 判断是否为 TAG
                        if s_note_upper in ['TAG', 'TAGS']:
                             is_tag_field = True
                             clean_note = ""  # 如果仅仅是 TAG 标记，则不作为字段名称
                        else:
                             # 如果包含 TAG 但还有其他内容，也认为是 TAG 字段，但保留注释内容
                             if 'TAG' in s_note_upper:
                                 is_tag_field = True
                             clean_note = s_note

                    # 如果清理后的注释为空，则使用字段代码作为名称
                    field_name = clean_note if clean_note else field_code
                    
                    tdengine_fields[field_code] = {
                        'tdengine_type': tdengine_type,
                        'field_type': map_tdengine_type_to_field_type(tdengine_type),
                        'note': note,
                        'field_name': field_name,
                        'is_tag': is_tag_field
                    }
            
            await connector.close()
            
        except Exception as e:
            logger.error(f"查询 TDengine 超级表失败: {str(e)}")
            return formatter.internal_error(f"查询 TDengine 超级表失败: {str(e)}")
        
        # 4. 对比分析
        configured_set = set(configured_dict.keys())
        tdengine_set = set(tdengine_fields.keys())
        
        # 已配置且匹配的字段
        matched_fields = []
        for field_code in configured_set & tdengine_set:
            matched_fields.append({
                'field_code': field_code,
                **configured_dict[field_code],
                **tdengine_fields[field_code]
            })
        
        # 未配置的字段（建议配置）
        missing_fields = []
        for field_code in tdengine_set - configured_set:
            missing_fields.append({
                'field_code': field_code,
                **tdengine_fields[field_code],
                'suggested': True
            })
        
        # 多余的字段（TDengine 中不存在）
        extra_fields = []
        for field_code in configured_set - tdengine_set:
            extra_fields.append({
                'field_code': field_code,
                **configured_dict[field_code],
                'invalid': True
            })
        
        return formatter.success(
            data={
                'device_type_code': device_type_code,
                'device_type_name': device_type.type_name,
                'stable_name': device_type.tdengine_stable_name,
                'matched_fields': matched_fields,
                'missing_fields': missing_fields,
                'extra_fields': extra_fields,
                'statistics': {
                    'total_tdengine_fields': len(tdengine_fields),
                    'total_configured_fields': len(configured_dict),
                    'matched_count': len(matched_fields),
                    'missing_count': len(missing_fields),
                    'extra_count': len(extra_fields),
                    'match_rate': f"{len(matched_fields)/len(tdengine_fields)*100:.1f}%" if tdengine_fields else "0%"
                }
            },
            message="获取字段配置建议成功"
        )
        
    except Exception as e:
        logger.error(f"获取字段建议失败: {str(e)}")
        return formatter.internal_error(f"获取字段建议失败: {str(e)}")

from pydantic import BaseModel

class SyncFieldsRequest(BaseModel):
    device_type_code: str
    field_codes: List[str]


@router.get("/tdengine/device-tags/{stable_name}/{device_code}", summary="获取设备TAG数据")
async def get_device_tags(
    request: Request,
    stable_name: str,
    device_code: str,
    current_user: User = DependAuth
):
    """
    从 TDengine 获取指定设备的 TAG 字段数据
    
    - **stable_name**: 超级表名称
    - **device_code**: 设备编码
    
    返回该设备的所有 TAG 字段值
    """
    try:
        formatter = create_formatter(request)
        
        logger.info(f"开始获取设备TAG数据: stable_name={stable_name}, device_code={device_code}")
        
        # 连接 TDengine
        connector = TDengineConnector()
        
        try:
            # 如果表名不包含数据库前缀，添加数据库名
            if '.' not in stable_name:
                full_stable_name = f"{connector.database}.{stable_name}"
            else:
                full_stable_name = stable_name
            
            logger.info(f"完整超级表名: {full_stable_name}")
            
            # 1. 先获取超级表结构，识别 TAG 字段
            if '.' in full_stable_name:
                db_name, table_name = full_stable_name.split('.', 1)
                describe_sql = f"DESCRIBE `{db_name}`.`{table_name}`"
            else:
                describe_sql = f"DESCRIBE `{full_stable_name}`"
            
            logger.info(f"查询超级表结构SQL: {describe_sql}")
            describe_result = await connector.execute_sql(describe_sql)
            
            if not describe_result or 'data' not in describe_result:
                logger.error(f"无法获取超级表结构: {describe_result}")
                return formatter.internal_error("无法获取超级表结构")
            
            logger.info(f"超级表结构查询结果: {describe_result}")
            
            # 提取 TAG 字段名
            tag_fields = []
            for row in describe_result['data']:
                field_name = row[0]
                note = row[3] if len(row) > 3 else ''
                
                # 判断是否为 TAG
                if note:
                    note_str = str(note).strip().upper()
                    if note_str in ['TAG', 'TAGS'] or 'TAG' in note_str:
                        tag_fields.append(field_name)
                        logger.info(f"识别到TAG字段: {field_name}")
            
            logger.info(f"所有TAG字段: {tag_fields}")
            
            if not tag_fields:
                return formatter.bad_request(
                    message="该超级表没有TAG字段"
                )
            
            # 2. 查询设备的 TAG 数据
            # 尝试多种可能的设备编码字段名
            device_code_fields = ['device_code', 'device_id', 'deviceCode', 'deviceId', 'tbname']
            query_field = None
            for field in device_code_fields:
                if field in tag_fields:
                    query_field = field
                    logger.info(f"找到设备编码字段: {query_field}")
                    break
            
            if not query_field:
                logger.error(f"未找到设备编码字段，可用TAG字段: {tag_fields}")
                return formatter.bad_request(
                    message=f"超级表中未找到设备编码字段。可用TAG字段: {', '.join(tag_fields)}"
                )
            
            # 构建查询 SQL - 查询最新的一条记录获取 TAG 值
            tag_fields_str = ', '.join(tag_fields)
            
            # 构建完整的表名查询
            if '.' in full_stable_name:
                db_name, table_name = full_stable_name.split('.', 1)
                query_sql = f"SELECT {tag_fields_str} FROM `{db_name}`.`{table_name}` WHERE `{query_field}`='{device_code}' LIMIT 1"
            else:
                query_sql = f"SELECT {tag_fields_str} FROM `{full_stable_name}` WHERE `{query_field}`='{device_code}' LIMIT 1"
            
            logger.info(f"查询设备TAG数据SQL: {query_sql}")
            
            query_result = await connector.execute_sql(query_sql)
            logger.info(f"查询结果: {query_result}")
            
            if not query_result or 'data' not in query_result or not query_result['data']:
                logger.warning(f"未找到设备数据: device_code={device_code}, stable_name={stable_name}")
                
                # 构建友好的错误提示
                error_message = f"未找到设备 '{device_code}' 的TAG数据\n\n"
                error_message += "可能的原因：\n"
                error_message += "1. 该设备尚未向TDengine写入任何数据\n"
                error_message += "2. 设备编码不匹配（请检查设备编码是否正确）\n"
                error_message += f"3. 数据可能在其他超级表中（当前查询: {stable_name}）\n\n"
                error_message += "建议操作：\n"
                error_message += "• 确认设备已启动并正常运行\n"
                error_message += "• 检查数据采集服务是否正常\n"
                error_message += "• 在TDengine中手动查询确认数据是否存在"
                
                return formatter.not_found(message=error_message)
            
            # 3. 构建返回数据
            row = query_result['data'][0]
            tag_data = {}
            for i, field_name in enumerate(tag_fields):
                if i < len(row):
                    tag_data[field_name] = row[i]
            
            logger.info(f"成功获取设备 {device_code} 的 TAG 数据: {tag_data}")
            
            return formatter.success(
                data=tag_data,
                message=f"成功获取 {len(tag_data)} 个TAG字段"
            )
            
        except Exception as e:
            logger.error(f"查询TDengine时发生异常: {str(e)}", exc_info=True)
            return formatter.internal_error(f"查询TDengine失败: {str(e)}")
        finally:
            await connector.close()
        
    except Exception as e:
        logger.error(f"获取设备TAG数据失败: {str(e)}", exc_info=True)
        return formatter.internal_error(f"获取设备TAG数据失败: {str(e)}")

@router.post("/tdengine/sync-fields", summary="同步TDengine字段到配置")
async def sync_fields(
    request: Request,
    sync_data: SyncFieldsRequest,
    current_user: User = DependAuth
):
    """
    同步 TDengine 字段到设备字段配置
    
    - **device_type_code**: 设备类型代码
    - **field_codes**: 要同步的字段代码列表
    """
    try:
        formatter = create_formatter(request)
        device_type_code = sync_data.device_type_code
        field_codes = sync_data.field_codes
        
        if not field_codes:
            return formatter.bad_request("请选择要同步的字段")
            
        # 1. 获取设备类型
        device_type = await DeviceType.get_or_none(type_code=device_type_code)
        if not device_type:
            return formatter.not_found(f"设备类型不存在: {device_type_code}")
            
        # 2. 获取 TDengine 字段信息
        connector = TDengineConnector()
        try:
            stable_name = device_type.tdengine_stable_name
            if '.' not in stable_name:
                stable_name = f"{connector.database}.{stable_name}"
            
            # TDengine 对表名大小写敏感，使用反引号包裹表名
            result = await connector.execute_sql(f"DESCRIBE `{stable_name}`")
            if not result or 'data' not in result:
                return formatter.internal_error("无法获取TDengine表结构")
                
            # 构建字段映射
            td_fields = {}
            for row in result['data']:
                # row: [field_name, type, length, note]
                name = row[0]
                type_ = row[1]
                note = row[3] if len(row) > 3 else ''
                
                # 不排除任何字段，包括 ts 时间戳字段
                # 判断是否为 TAG
                is_tag = False
                if note:
                    note_str = str(note).strip().upper()
                    if note_str in ['TAG', 'TAGS'] or 'TAG' in note_str:
                        is_tag = True
                
                td_fields[name] = {
                    'type': type_,
                    'field_type': map_tdengine_type_to_field_type(type_),
                    'is_tag': is_tag,
                    'field_category': 'TAG' if is_tag else 'COL'
                }
        finally:
            await connector.close()
            
        # 3. 创建或更新字段
        from app.models.device import DeviceField
        
        created_count = 0
        updated_count = 0
        errors = []
        
        for code in field_codes:
            if code not in td_fields:
                errors.append(f"字段 {code} 在TDengine中不存在")
                continue
                
            td_info = td_fields[code]
            
            # 检查是否存在
            field = await DeviceField.get_or_none(
                device_type_code=device_type_code,
                field_code=code
            )
            
            if field:
                # 更新现有字段 (可选，这里主要用于补全信息)
                # field.field_type = td_info['field_type']
                # await field.save()
                updated_count += 1
            else:
                # 创建新字段
                await DeviceField.create(
                    device_type_code=device_type_code,
                    field_code=code,
                    field_name=code,  # 默认使用代码作为名称
                    field_type=td_info['field_type'],
                    field_category='data_collection',
                    is_active=True,
                    is_monitoring_key=True, # 默认作为监控字段
                    is_alarm_enabled=False,
                    description=f"From TDengine {td_info['type']}"
                )
                created_count += 1
                
        return formatter.success(
            data={
                'created': created_count,
                'updated': updated_count,
                'errors': errors
            },
            message=f"同步完成: 新增 {created_count}, 更新 {updated_count}"
        )
        
    except Exception as e:
        logger.error(f"同步字段失败: {str(e)}")
        return formatter.internal_error(f"同步字段失败: {str(e)}")

