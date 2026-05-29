"""cache/rag_cache.py â?RAG result cache with hash-based keys"""
import hashlib
from common.cache.redis_cache import RedisCache


class RAGCache:
    def __init__(self, redis_cache: RedisCache):
        self.cache = redis_cache

    def _query_hash(self, query: str, doc_types: list[str] | None) -> str:
        content = query + "|" + ",".join(sorted(doc_types or []))
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    async def get(self, query: str, doc_types: list[str] | None = None) -> list[dict] | None:
        key = self._query_hash(query, doc_types)
        return await self.cache.get("rag", key)

    async def set(self, query: str, results: list[dict], doc_types: list[str] | None = None, ttl: int = 300) -> None:
        key = self._query_hash(query, doc_types)
        await self.cache.set("rag", key, results, ttl=ttl)
