"""services/rag_service.py"""
from services.base import BaseService


class RAGService(BaseService):
    """RAG（检索增强生成）服务，提供向量搜索和混合检索功能。

    继承自 BaseService，支持通用混合搜索、SOP 文档搜索和 FMEA 文档搜索。
    """

    async def search(self, query_vector: list[float], doc_types: list[str] | None = None, top_k: int = 10) -> list[dict]:
        """混合搜索：基于查询向量在指定文档类型中进行检索。

        Args:
            query_vector: 查询向量（由 EmbeddingService 生成）。
            doc_types: 可选的文档类型过滤列表，如 ["sop", "fmea"]。为 None 时搜索所有类型。
            top_k: 返回的最相似结果数，默认 10。

        Returns:
            list[dict]: 检索结果列表，每个元素包含文档内容和相似度分数。
        """
        return await self.uow.repositories.rag.hybrid_search(query_vector, doc_types, top_k)

    async def search_sop(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        """在 SOP（标准操作规程）文档库中搜索。

        Args:
            query_vector: 查询向量。
            top_k: 返回的最相似结果数，默认 5。

        Returns:
            list[dict]: SOP 检索结果列表。
        """
        return await self.uow.repositories.rag.search_sop(query_vector, top_k)

    async def search_fmea(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        """在 FMEA（失效模式与影响分析）文档库中搜索。

        Args:
            query_vector: 查询向量。
            top_k: 返回的最相似结果数，默认 5。

        Returns:
            list[dict]: FMEA 检索结果列表。
        """
        return await self.uow.repositories.rag.search_fmea(query_vector, top_k)
