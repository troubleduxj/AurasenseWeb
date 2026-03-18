# -*- coding: utf-8 -*-
"""
WebSocket 实时数据推送端点

提供 WebSocket 连接端点，支持实时数据订阅和推送。

Requirements:
- 6.1: 接受订阅请求
- 6.5: 无效 view_code 返回错误
"""

import uuid
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.services.data_view.realtime_push import websocket_push_service
from app.log import logger


# 创建 WebSocket 路由器
router = APIRouter()


@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket 实时数据推送端点
    
    客户端可以通过此端点订阅数据视图的实时更新。
    
    支持的消息类型：
    - subscribe: 订阅数据更新
      请求: {"action": "subscribe", "view_code": "xxx", "device_code": "xxx"}
      响应: {"status": "subscribed", "view_code": "xxx", "device_code": "xxx"}
      
    - unsubscribe: 取消订阅
      请求: {"action": "unsubscribe", "view_code": "xxx", "device_code": "xxx"}
      响应: {"status": "unsubscribed", "view_code": "xxx", "device_code": "xxx"}
      
    - ping: 心跳检测
      请求: {"action": "ping"}
      响应: {"status": "pong"}
    
    数据推送格式：
    {
        "type": "data_update",
        "view_code": "xxx",
        "device_code": "xxx",
        "data": {...},
        "timestamp": "2024-01-01T00:00:00"
    }
    
    错误响应格式：
    {"status": "error", "message": "错误描述"}
    
    Requirements:
    - 6.1: WHEN a client connects to the WebSocket endpoint, THE WebSocket_Push_Service 
           SHALL accept subscription requests for specific view_code and device_code combinations
    - 6.5: WHEN a subscription request contains an invalid view_code, THE WebSocket_Push_Service 
           SHALL return an error message
    """
    # 生成唯一连接 ID
    connection_id = str(uuid.uuid4())
    
    # 接受连接并注册
    await websocket_push_service.connect(websocket, connection_id)
    logger.info(f"[WebSocket] 客户端已连接: {connection_id}")
    
    try:
        while True:
            # 接收客户端消息
            message = await websocket.receive_text()
            logger.debug(f"[WebSocket] 收到消息: {connection_id} -> {message}")
            
            # 处理消息并获取响应
            response = await websocket_push_service.handle_message(connection_id, message)
            
            # 如果有响应，发送给客户端
            if response:
                await websocket.send_json(response)
                logger.debug(f"[WebSocket] 发送响应: {connection_id} <- {response}")
                
    except WebSocketDisconnect:
        # 客户端断开连接
        logger.info(f"[WebSocket] 客户端断开连接: {connection_id}")
        await websocket_push_service.disconnect(connection_id)
    except Exception as e:
        # 其他异常
        logger.error(f"[WebSocket] 连接异常: {connection_id}, 错误: {e}")
        await websocket_push_service.disconnect(connection_id)
