"""cache/query_cache.py â?SQL query result cache"""
from common.cache.redis_cache import RedisCache


class QueryCache:
    def __init__(self, redis_cache: RedisCache):
        self.cache = redis_cache

    async def get(self, query_name: str, params_hash: str) -> list[dict] | None:
        key = f"{query_name}:{params_hash}"
        return await self.cache.get("query", key)

    async def set(self, query_name: str, params_hash: str, results: list[dict], ttl: int = 300) -> None:
        key = f"{query_name}:{params_hash}"
        await self.cache.set("query", key, results, ttl=ttl)
