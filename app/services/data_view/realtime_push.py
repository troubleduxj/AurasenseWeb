# -*- coding: utf-8 -*-
"""
WebSocket 实时推送服务模块

提供 WebSocket 连接管理、订阅管理和实时数据推送功能。
支持多服务器实例间的订阅同步（通过 Redis Pub/Sub）。

Requirements:
- 6.6: 使用 Redis 管理跨多服务器实例的订阅状态
"""

from typing import Dict, Set, Optional
from datetime import datetime
from fastapi import WebSocket
import json
import asyncio

from app.core.redis import redis_client, get_redis_client
from app.log import logger


# Redis Pub/Sub 频道前缀
REDIS_PUBSUB_CHANNEL = "ws:push:channel"


class WebSocketPushService:
    """WebSocket 实时推送服务
    
    负责管理 WebSocket 连接、订阅关系和数据推送。
    支持多实例部署，通过 Redis 同步订阅状态。
    
    Requirements:
    - 6.1: 接受订阅请求
    - 6.2: 推送数据更新
    - 6.3: 断开连接时清理资源
    - 6.4: 支持多订阅
    - 6.5: 无效 view_code 返回错误
    - 6.6: 使用 Redis 管理跨多服务器实例的订阅状态
    """
    
    def __init__(self):
        # 本地连接管理
        self._connections: Dict[str, WebSocket] = {}  # connection_id -> websocket
        self._subscriptions: Dict[str, Set[str]] = {}  # subscription_key -> connection_ids
        # 反向索引：connection_id -> subscription_keys (用于快速清理)
        self._connection_subscriptions: Dict[str, Set[str]] = {}  # connection_id -> subscription_keys
        # Redis Pub/Sub 订阅任务
        self._pubsub_task: Optional[asyncio.Task] = None
        self._pubsub_running: bool = False
    
    def _make_subscription_key(self, view_code: str, device_code: str) -> str:
        """生成订阅键
        
        Args:
            view_code: 数据视图编码
            device_code: 设备编码
            
        Returns:
            订阅键字符串
        """
        return f"ws:sub:{view_code}:{device_code}"
    
    async def start_pubsub_listener(self) -> None:
        """启动 Redis Pub/Sub 监听器
        
        监听来自其他服务器实例的推送消息，实现跨实例数据同步。
        
        Requirements: 6.6
        """
        if self._pubsub_running:
            logger.warning("[WebSocket] Pub/Sub 监听器已在运行")
            return
        
        self._pubsub_running = True
        self._pubsub_task = asyncio.create_task(self._pubsub_listener_loop())
        logger.info("[WebSocket] Redis Pub/Sub 监听器已启动")
    
    async def stop_pubsub_listener(self) -> None:
        """停止 Redis Pub/Sub 监听器
        
        Requirements: 6.6
        """
        self._pubsub_running = False
        if self._pubsub_task:
            self._pubsub_task.cancel()
            try:
                await self._pubsub_task
            except asyncio.CancelledError:
                pass
            self._pubsub_task = None
        logger.info("[WebSocket] Redis Pub/Sub 监听器已停止")
    
    async def _pubsub_listener_loop(self) -> None:
        """Pub/Sub 监听循环
        
        持续监听 Redis Pub/Sub 频道，接收其他实例的推送消息。
        
        Requirements: 6.6
        """
        while self._pubsub_running:
            try:
                client = await get_redis_client()
                if not client.redis:
                    logger.warning("[WebSocket] Redis 未连接，等待重试...")
                    await asyncio.sleep(5)
                    continue
                
                # 创建 Pub/Sub 对象
                pubsub = client.redis.pubsub()
                await pubsub.subscribe(REDIS_PUBSUB_CHANNEL)
                logger.info(f"[WebSocket] 已订阅 Redis 频道: {REDIS_PUBSUB_CHANNEL}")
                
                # 监听消息
                async for message in pubsub.listen():
                    if not self._pubsub_running:
                        break
                    
                    if message["type"] == "message":
                        await self._handle_pubsub_message(message["data"])
                
                await pubsub.unsubscribe(REDIS_PUBSUB_CHANNEL)
                await pubsub.close()
                
            except asyncio.CancelledError:
                logger.info("[WebSocket] Pub/Sub 监听器被取消")
                break
            except Exception as e:
                logger.error(f"[WebSocket] Pub/Sub 监听器错误: {e}")
                await asyncio.sleep(5)  # 错误后等待重试
    
    async def _handle_pubsub_message(self, data: str) -> None:
        """处理 Pub/Sub 消息
        
        接收其他实例发布的推送消息，转发给本地订阅的客户端。
        
        Args:
            data: JSON 格式的消息数据
            
        Requirements: 6.6
        """
        try:
            message = json.loads(data)
            view_code = message.get("view_code")
            device_code = message.get("device_code")
            push_data = message.get("data")
            source_instance = message.get("source_instance")
            
            if not view_code or not device_code:
                return
            
            # 推送给本地订阅的客户端（不再发布到 Redis，避免循环）
            await self._push_to_local_subscribers(view_code, device_code, push_data)
            
        except json.JSONDecodeError:
            logger.warning("[WebSocket] 收到无效的 Pub/Sub 消息")
        except Exception as e:
            logger.error(f"[WebSocket] 处理 Pub/Sub 消息失败: {e}")
    
    async def _push_to_local_subscribers(
        self,
        view_code: str,
        device_code: str,
        data: Dict
    ) -> int:
        """推送数据给本地订阅者
        
        仅推送给当前实例的本地连接，不发布到 Redis。
        
        Args:
            view_code: 数据视图编码
            device_code: 设备编码
            data: 要推送的数据
            
        Returns:
            成功推送的客户端数量
        """
        sub_key = self._make_subscription_key(view_code, device_code)
        pushed_count = 0
        
        conn_ids = self._subscriptions.get(sub_key, set())
        
        message = json.dumps({
            "type": "data_update",
            "view_code": view_code,
            "device_code": device_code,
            "data": data,
            "timestamp": datetime.now().isoformat()
        }, ensure_ascii=False)
        
        for conn_id in list(conn_ids):
            websocket = self._connections.get(conn_id)
            if websocket:
                try:
                    await websocket.send_text(message)
                    pushed_count += 1
                except Exception as e:
                    logger.error(f"[WebSocket] 推送失败: {conn_id}, {e}")
                    # 推送失败时断开连接
                    await self.disconnect(conn_id)
        
        return pushed_count
    
    async def _publish_to_redis(
        self,
        view_code: str,
        device_code: str,
        data: Dict
    ) -> bool:
        """发布推送消息到 Redis Pub/Sub
        
        将推送消息发布到 Redis，让其他服务器实例也能收到。
        
        Args:
            view_code: 数据视图编码
            device_code: 设备编码
            data: 要推送的数据
            
        Returns:
            发布是否成功
            
        Requirements: 6.6
        """
        try:
            client = await get_redis_client()
            if not client.redis:
                logger.warning("[WebSocket] Redis 未连接，无法发布消息")
                return False
            
            message = json.dumps({
                "view_code": view_code,
                "device_code": device_code,
                "data": data,
                "source_instance": id(self),  # 用于标识消息来源
                "timestamp": datetime.now().isoformat()
            }, ensure_ascii=False)
            
            await client.redis.publish(REDIS_PUBSUB_CHANNEL, message)
            return True
            
        except Exception as e:
            logger.error(f"[WebSocket] 发布到 Redis 失败: {e}")
            return False
    
    async def get_all_subscribers(self, view_code: str, device_code: str) -> Set[str]:
        """获取所有订阅者（包括其他实例）
        
        从 Redis 获取所有订阅了指定视图/设备的连接 ID。
        
        Args:
            view_code: 数据视图编码
            device_code: 设备编码
            
        Returns:
            所有订阅者的连接 ID 集合
            
        Requirements: 6.6
        """
        sub_key = self._make_subscription_key(view_code, device_code)
        all_subscribers = set()
        
        try:
            client = await get_redis_client()
            if client.redis:
                # 从 Redis 获取所有订阅者
                members = await client.redis.smembers(sub_key)
                all_subscribers.update(members)
        except Exception as e:
            logger.warning(f"[WebSocket] 从 Redis 获取订阅者失败: {e}")
        
        return all_subscribers
    
    async def connect(self, websocket: WebSocket, connection_id: str) -> None:
        """处理新连接
        
        接受 WebSocket 连接并注册到连接管理器。
        
        Args:
            websocket: WebSocket 连接对象
            connection_id: 连接唯一标识符
            
        Requirements: 6.1
        """
        await websocket.accept()
        self._connections[connection_id] = websocket
        self._connection_subscriptions[connection_id] = set()
        logger.info(f"[WebSocket] 新连接: {connection_id}")
    
    async def disconnect(self, connection_id: str) -> None:
        """处理断开连接
        
        清理连接的所有订阅关系并释放资源。
        
        Args:
            connection_id: 连接唯一标识符
            
        Requirements: 6.3
        """
        # 获取该连接的所有订阅键
        sub_keys = self._connection_subscriptions.get(connection_id, set()).copy()
        
        # 清理所有订阅
        for sub_key in sub_keys:
            if sub_key in self._subscriptions:
                self._subscriptions[sub_key].discard(connection_id)
                if not self._subscriptions[sub_key]:
                    del self._subscriptions[sub_key]
            
            # 从 Redis 中移除订阅关系
            try:
                client = await get_redis_client()
                if client.redis:
                    await client.redis.srem(sub_key, connection_id)
            except Exception as e:
                logger.warning(f"[WebSocket] Redis 清理订阅失败: {e}")
        
        # 移除连接订阅索引
        self._connection_subscriptions.pop(connection_id, None)
        
        # 移除连接
        self._connections.pop(connection_id, None)
        logger.info(f"[WebSocket] 断开连接: {connection_id}")
    
    async def subscribe(
        self,
        connection_id: str,
        view_code: str,
        device_code: str
    ) -> bool:
        """订阅数据更新
        
        为指定连接订阅特定视图和设备的数据更新。
        支持同一连接订阅多个视图/设备组合。
        
        Args:
            connection_id: 连接唯一标识符
            view_code: 数据视图编码
            device_code: 设备编码
            
        Returns:
            订阅是否成功
            
        Requirements: 6.1, 6.4
        """
        # 检查连接是否存在
        if connection_id not in self._connections:
            logger.warning(f"[WebSocket] 订阅失败，连接不存在: {connection_id}")
            return False
        
        sub_key = self._make_subscription_key(view_code, device_code)
        
        # 添加到本地订阅管理
        if sub_key not in self._subscriptions:
            self._subscriptions[sub_key] = set()
        
        self._subscriptions[sub_key].add(connection_id)
        
        # 更新连接订阅索引
        if connection_id not in self._connection_subscriptions:
            self._connection_subscriptions[connection_id] = set()
        self._connection_subscriptions[connection_id].add(sub_key)
        
        # 存储到 Redis（支持多实例）
        try:
            client = await get_redis_client()
            if client.redis:
                await client.redis.sadd(sub_key, connection_id)
        except Exception as e:
            logger.warning(f"[WebSocket] Redis 存储订阅失败: {e}")
        
        logger.info(f"[WebSocket] 订阅: {connection_id} -> {view_code}/{device_code}")
        return True
    
    async def unsubscribe(
        self,
        connection_id: str,
        view_code: str,
        device_code: str
    ) -> bool:
        """取消订阅
        
        取消指定连接对特定视图和设备的订阅。
        
        Args:
            connection_id: 连接唯一标识符
            view_code: 数据视图编码
            device_code: 设备编码
            
        Returns:
            取消订阅是否成功
        """
        sub_key = self._make_subscription_key(view_code, device_code)
        
        # 从本地订阅管理中移除
        if sub_key in self._subscriptions:
            self._subscriptions[sub_key].discard(connection_id)
            if not self._subscriptions[sub_key]:
                del self._subscriptions[sub_key]
        
        # 更新连接订阅索引
        if connection_id in self._connection_subscriptions:
            self._connection_subscriptions[connection_id].discard(sub_key)
        
        # 从 Redis 中移除
        try:
            client = await get_redis_client()
            if client.redis:
                await client.redis.srem(sub_key, connection_id)
        except Exception as e:
            logger.warning(f"[WebSocket] Redis 移除订阅失败: {e}")
        
        logger.info(f"[WebSocket] 取消订阅: {connection_id} -> {view_code}/{device_code}")
        return True
    
    async def push_update(
        self,
        view_code: str,
        device_code: str,
        data: Dict
    ) -> int:
        """推送数据更新
        
        向所有订阅了指定视图和设备的客户端推送数据更新。
        同时通过 Redis Pub/Sub 通知其他服务器实例。
        集成告警检测功能。
        
        Args:
            view_code: 数据视图编码
            device_code: 设备编码
            data: 要推送的数据
            
        Returns:
            成功推送的本地客户端数量
            
        Requirements: 6.2, 6.6
        """
        # 0. 集成告警检测：在推送数据前检测是否触发告警
        try:
            from app.services.alarm_detection import check_and_trigger_alarms
            
            # 从数据中提取必要信息
            device_name = data.get("device_name")
            device_type_code = data.get("device_type_code") or data.get("type_code")
            
            if device_code and device_type_code:
                # 执行告警检测
                triggered_alarms = await check_and_trigger_alarms(
                    device_code=device_code,
                    device_name=device_name,
                    device_type_code=device_type_code,
                    data=data
                )
                
                if triggered_alarms:
                    logger.info(f"[告警检测] 设备 {device_code} 触发了 {len(triggered_alarms)} 条告警")
        except Exception as alarm_error:
            logger.error(f"[告警检测] 检测失败: {str(alarm_error)}")
        
        # 1. 推送给本地订阅者
        local_pushed = await self._push_to_local_subscribers(view_code, device_code, data)
        
        # 2. 发布到 Redis Pub/Sub，通知其他实例
        await self._publish_to_redis(view_code, device_code, data)
        
        if local_pushed > 0:
            logger.debug(f"[WebSocket] 推送完成: {view_code}/{device_code}, 本地推送数量: {local_pushed}")
        
        return local_pushed
    
    async def handle_message(
        self,
        connection_id: str,
        message: str
    ) -> Optional[Dict]:
        """处理客户端消息
        
        解析并处理客户端发送的消息，支持以下操作：
        - subscribe: 订阅数据更新
        - unsubscribe: 取消订阅
        - ping: 心跳检测
        
        Args:
            connection_id: 连接唯一标识符
            message: 客户端发送的 JSON 消息
            
        Returns:
            响应消息字典，如果无需响应则返回 None
            
        Requirements: 6.1, 6.5
        """
        try:
            data = json.loads(message)
            action = data.get("action")
            
            if action == "subscribe":
                view_code = data.get("view_code")
                device_code = data.get("device_code")
                
                # 验证必要参数 (Requirement 6.5)
                if not view_code or not device_code:
                    return {
                        "status": "error",
                        "message": "Missing view_code or device_code"
                    }
                
                # 执行订阅
                success = await self.subscribe(connection_id, view_code, device_code)
                if success:
                    return {
                        "status": "subscribed",
                        "view_code": view_code,
                        "device_code": device_code
                    }
                else:
                    return {
                        "status": "error",
                        "message": "Subscription failed"
                    }
            
            elif action == "unsubscribe":
                view_code = data.get("view_code")
                device_code = data.get("device_code")
                
                if not view_code or not device_code:
                    return {
                        "status": "error",
                        "message": "Missing view_code or device_code"
                    }
                
                await self.unsubscribe(connection_id, view_code, device_code)
                return {
                    "status": "unsubscribed",
                    "view_code": view_code,
                    "device_code": device_code
                }
            
            elif action == "ping":
                return {"status": "pong"}
            
            else:
                return {
                    "status": "error",
                    "message": f"Unknown action: {action}"
                }
            
        except json.JSONDecodeError:
            return {
                "status": "error",
                "message": "Invalid JSON"
            }
    
    def get_connection_count(self) -> int:
        """获取当前连接数量
        
        Returns:
            当前活跃连接数量
        """
        return len(self._connections)
    
    def get_subscription_count(self) -> int:
        """获取当前订阅数量
        
        Returns:
            当前活跃订阅数量
        """
        return sum(len(conn_ids) for conn_ids in self._subscriptions.values())
    
    def get_stats(self) -> Dict:
        """获取服务统计信息
        
        Returns:
            包含连接数、订阅数等统计信息的字典
        """
        return {
            "connections": self.get_connection_count(),
            "subscriptions": self.get_subscription_count(),
            "subscription_keys": len(self._subscriptions),
            "pubsub_running": self._pubsub_running
        }
    
    def is_pubsub_running(self) -> bool:
        """检查 Pub/Sub 监听器是否运行中
        
        Returns:
            Pub/Sub 监听器是否正在运行
        """
        return self._pubsub_running


# 全局实例
websocket_push_service = WebSocketPushService()
