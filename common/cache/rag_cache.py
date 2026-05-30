"""cache/rag_cache.py — RAG 检索结果缓存，使用哈希键。"""
import hashlib
from common.cache.redis_cache import RedisCache


class RAGCache:
    """RAG 检索结果缓存类，基于 RedisCache 实现。

    使用 SHA256 哈希对查询内容和文档类型组合生成唯一缓存键，
    在 "rag" 命名空间下进行存取。
    """

    def __init__(self, redis_cache: RedisCache):
        """初始化 RAG 缓存。

        Args:
            redis_cache: Redis 缓存实例。
        """
        self.cache = redis_cache

    def _query_hash(self, query: str, doc_types: list[str] | None) -> str:
        """生成查询的 SHA256 哈希键。

        Args:
            query: 查询文本。
            doc_types: 文档类型列表，可为 None。

        Returns:
            查询内容的 16 位十六进制哈希字符串。
        """
        content = query + "|" + ",".join(sorted(doc_types or []))
        return hashlib.sha256(content.encode()).hexdigest()[:16]

    async def get(self, query: str, doc_types: list[str] | None = None) -> list[dict] | None:
        """获取缓存的 RAG 检索结果。

        Args:
            query: 查询文本。
            doc_types: 可选的文档类型过滤列表。

        Returns:
            缓存的检索结果列表，若未命中则返回 None。
        """
        key = self._query_hash(query, doc_types)
        return await self.cache.get("rag", key)

    async def set(self, query: str, results: list[dict], doc_types: list[str] | None = None, ttl: int = 300) -> None:
        """缓存 RAG 检索结果。

        Args:
            query: 查询文本。
            results: RAG 检索结果列表。
            doc_types: 可选的文档类型过滤列表。
            ttl: 缓存过期时间（秒），默认 300 秒。
        """
        key = self._query_hash(query, doc_types)
        await self.cache.set("rag", key, results, ttl=ttl)
