"""cache/redis_cache.py — Redis-based caching with factory-aware key prefixes"""
import json
from typing import Any
from redis.asyncio import Redis


class RedisCache:
    def __init__(self, redis_client: Redis, factory_id: str):
        self._redis = redis_client
        self._prefix = f"{factory_id}:cache"

    def _key(self, namespace: str, key: str) -> str:
        return f"{self._prefix}:{namespace}:{key}"

    async def get(self, namespace: str, key: str) -> Any | None:
        full_key = self._key(namespace, key)
        value = await self._redis.get(full_key)
        if value:
            return json.loads(value)
        return None

    async def set(self, namespace: str, key: str, value: Any, ttl: int = 300) -> None:
        full_key = self._key(namespace, key)
        await self._redis.setex(full_key, ttl, json.dumps(value, default=str))

    async def delete(self, namespace: str, key: str) -> None:
        full_key = self._key(namespace, key)
        await self._redis.delete(full_key)

    async def clear_namespace(self, namespace: str) -> None:
        pattern = f"{self._prefix}:{namespace}:*"
        cursor = 0
        while True:
            cursor, keys = await self._redis.scan(cursor=cursor, match=pattern, count=100)
            if keys:
                await self._redis.delete(*keys)
            if cursor == 0:
                break
