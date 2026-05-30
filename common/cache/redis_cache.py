"""cache/redis_cache.py — 基于 Redis 的缓存实现，支持工厂感知的键前缀。"""
import json
from typing import Any
from redis.asyncio import Redis


class RedisCache:
    """基于 Redis 的异步缓存类，支持命名空间隔离和工厂前缀。

    Attributes:
        _redis: Redis 异步客户端实例。
        _prefix: 缓存键前缀，格式为 "{factory_id}:cache"。
    """

    def __init__(self, redis_client: Redis, factory_id: str):
        """初始化 Redis 缓存。

        Args:
            redis_client: Redis 异步客户端实例。
            factory_id: 工厂标识符，用于键前缀隔离不同工厂的缓存。
        """
        self._redis = redis_client
        self._prefix = f"{factory_id}:cache"

    def _key(self, namespace: str, key: str) -> str:
        """生成完整的缓存键。

        Args:
            namespace: 缓存命名空间。
            key: 缓存键。

        Returns:
            格式为 "{prefix}:{namespace}:{key}" 的完整缓存键字符串。
        """
        return f"{self._prefix}:{namespace}:{key}"

    async def get(self, namespace: str, key: str) -> Any | None:
        """从缓存中获取值。

        Args:
            namespace: 缓存命名空间。
            key: 缓存键。

        Returns:
            反序列化后的缓存值，若键不存在则返回 None。
        """
        full_key = self._key(namespace, key)
        value = await self._redis.get(full_key)
        if value:
            return json.loads(value)
        return None

    async def set(self, namespace: str, key: str, value: Any, ttl: int = 300) -> None:
        """将值写入缓存并设置过期时间。

        Args:
            namespace: 缓存命名空间。
            key: 缓存键。
            value: 要缓存的值（会被 JSON 序列化）。
            ttl: 过期时间（秒），默认 300 秒。
        """
        full_key = self._key(namespace, key)
        await self._redis.setex(full_key, ttl, json.dumps(value, default=str))

    async def delete(self, namespace: str, key: str) -> None:
        """从缓存中删除指定键。

        Args:
            namespace: 缓存命名空间。
            key: 缓存键。
        """
        full_key = self._key(namespace, key)
        await self._redis.delete(full_key)

    async def clear_namespace(self, namespace: str) -> None:
        """清除整个命名空间下的所有缓存键。

        Args:
            namespace: 要清除的缓存命名空间。
        """
        pattern = f"{self._prefix}:{namespace}:*"
        cursor = 0
        while True:
            cursor, keys = await self._redis.scan(cursor=cursor, match=pattern, count=100)
            if keys:
                await self._redis.delete(*keys)
            if cursor == 0:
                break
