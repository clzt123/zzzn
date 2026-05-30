"""cache/graph_cache.py — 图谱查询结果缓存。"""
from common.cache.redis_cache import RedisCache


class GraphCache:
    """图谱查询结果缓存类，基于 RedisCache 实现。

    使用 "graph" 命名空间进行缓存隔离，按查询名称和参数哈希键组合进行存取。
    """

    def __init__(self, redis_cache: RedisCache):
        """初始化图谱缓存。

        Args:
            redis_cache: Redis 缓存实例。
        """
        self.cache = redis_cache

    async def get(self, query_name: str, params_hash: str) -> list[dict] | None:
        """获取缓存的图谱查询结果。

        Args:
            query_name: 查询名称。
            params_hash: 查询参数的哈希值。

        Returns:
            缓存的查询结果列表，若未命中则返回 None。
        """
        key = f"{query_name}:{params_hash}"
        return await self.cache.get("graph", key)

    async def set(self, query_name: str, params_hash: str, results: list[dict], ttl: int = 300) -> None:
        """缓存图谱查询结果。

        Args:
            query_name: 查询名称。
            params_hash: 查询参数的哈希值。
            results: 查询结果列表。
            ttl: 缓存过期时间（秒），默认 300 秒。
        """
        key = f"{query_name}:{params_hash}"
        await self.cache.set("graph", key, results, ttl=ttl)
