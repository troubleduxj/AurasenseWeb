# -*- coding: utf-8 -*-
"""
数据视图缓存模块

提供内存缓存和可选的 Redis 缓存支持
"""

import time
import asyncio
from typing import Dict, Any, Optional
from abc import ABC, abstractmethod
from app.log import logger


class CacheBackend(ABC):
    """缓存后端抽象基类"""
    
    @abstractmethod
    async def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        pass
    
    @abstractmethod
    async def set(self, key: str, value: Any, ttl: int) -> None:
        """设置缓存值"""
        pass
    
    @abstractmethod
    async def delete(self, key: str) -> None:
        """删除缓存值"""
        pass
    
    @abstractmethod
    async def clear(self) -> None:
        """清空所有缓存"""
        pass


class MemoryCache(CacheBackend):
    """内存缓存实现"""
    
    def __init__(self, max_size: int = 1000):
        self._cache: Dict[str, Dict[str, Any]] = {}
        self._max_size = max_size
        self._lock = asyncio.Lock()
    
    async def get(self, key: str) -> Optional[Any]:
        """获取缓存值"""
        async with self._lock:
            if key not in self._cache:
                return None
            
            entry = self._cache[key]
            
            # 检查是否过期
            if entry['expires_at'] < time.time():
                del self._cache[key]
                return None
            
            return entry['value']
    
    async def set(self, key: str, value: Any, ttl: int) -> None:
        """设置缓存值"""
        async with self._lock:
            # 如果缓存已满，清理过期项
            if len(self._cache) >= self._max_size:
                await self._cleanup_expired()
            
            # 如果仍然满，删除最旧的项
            if len(self._cache) >= self._max_size:
                oldest_key = min(self._cache.keys(), key=lambda k: self._cache[k]['created_at'])
                del self._cache[oldest_key]
            
            self._cache[key] = {
                'value': value,
                'created_at': time.time(),
                'expires_at': time.time() + ttl
            }
    
    async def delete(self, key: str) -> None:
        """删除缓存值"""
        async with self._lock:
            if key in self._cache:
                del self._cache[key]
    
    async def clear(self) -> None:
        """清空所有缓存"""
        async with self._lock:
            self._cache.clear()
    
    async def _cleanup_expired(self) -> None:
        """清理过期缓存项"""
        current_time = time.time()
        expired_keys = [
            key for key, entry in self._cache.items()
            if entry['expires_at'] < current_time
        ]
        for key in expired_keys:
            del self._cache[key]
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        return {
            'size': len(self._cache),
            'max_size': self._max_size
        }


class DataViewCache:
    """数据视图缓存管理器"""
    
    def __init__(self, backend: Optional[CacheBackend] = None):
        """
        初始化缓存管理器
        
        Args:
            backend: 缓存后端，默认使用内存缓存
        """
        self._backend = backend or MemoryCache()
    
    def _build_key(self, view_code: str, device_code: str, params: Optional[Dict] = None) -> str:
        """构建缓存键"""
        key = f"data_view:{view_code}:{device_code}"
        if params:
            # 对参数进行排序以确保一致性
            sorted_params = sorted(params.items())
            params_str = "&".join(f"{k}={v}" for k, v in sorted_params)
            key = f"{key}:{params_str}"
        return key
    
    async def get(
        self, 
        view_code: str, 
        device_code: str, 
        params: Optional[Dict] = None
    ) -> Optional[Dict[str, Any]]:
        """
        获取缓存的查询结果
        
        Args:
            view_code: 视图编码
            device_code: 设备编码
            params: 查询参数
            
        Returns:
            缓存的查询结果，如果不存在或已过期则返回 None
        """
        key = self._build_key(view_code, device_code, params)
        result = await self._backend.get(key)
        
        if result is not None:
            logger.debug(f"[DataViewCache] 缓存命中: {key}")
        
        return result
    
    async def set(
        self, 
        view_code: str, 
        device_code: str, 
        data: Dict[str, Any],
        ttl: int,
        params: Optional[Dict] = None
    ) -> None:
        """
        设置缓存
        
        Args:
            view_code: 视图编码
            device_code: 设备编码
            data: 查询结果数据
            ttl: 缓存时间（秒）
            params: 查询参数
        """
        key = self._build_key(view_code, device_code, params)
        await self._backend.set(key, data, ttl)
        logger.debug(f"[DataViewCache] 缓存设置: {key}, TTL={ttl}s")
    
    async def invalidate(
        self, 
        view_code: str, 
        device_code: Optional[str] = None
    ) -> None:
        """
        使缓存失效
        
        Args:
            view_code: 视图编码
            device_code: 设备编码（可选，如果不提供则清除该视图的所有缓存）
        """
        if device_code:
            key = self._build_key(view_code, device_code)
            await self._backend.delete(key)
            logger.debug(f"[DataViewCache] 缓存失效: {key}")
        else:
            # 清除该视图的所有缓存（需要遍历，内存缓存支持）
            if isinstance(self._backend, MemoryCache):
                prefix = f"data_view:{view_code}:"
                async with self._backend._lock:
                    keys_to_delete = [
                        key for key in self._backend._cache.keys()
                        if key.startswith(prefix)
                    ]
                    for key in keys_to_delete:
                        del self._backend._cache[key]
                logger.debug(f"[DataViewCache] 视图缓存全部失效: {view_code}")
    
    async def clear_all(self) -> None:
        """清空所有缓存"""
        await self._backend.clear()
        logger.info("[DataViewCache] 所有缓存已清空")
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计信息"""
        if isinstance(self._backend, MemoryCache):
            return self._backend.get_stats()
        return {}


# 全局缓存实例
data_view_cache = DataViewCache()
