"""cache/graph_cache.py â?graph query result cache"""
from common.cache.redis_cache import RedisCache


class GraphCache:
    def __init__(self, redis_cache: RedisCache):
        self.cache = redis_cache

    async def get(self, query_name: str, params_hash: str) -> list[dict] | None:
        key = f"{query_name}:{params_hash}"
        return await self.cache.get("graph", key)

    async def set(self, query_name: str, params_hash: str, results: list[dict], ttl: int = 300) -> None:
        key = f"{query_name}:{params_hash}"
        await self.cache.set("graph", key, results, ttl=ttl)
