"""repositories/milvus/rag_repository.py — RAG hybrid search with factory filtering"""
from repositories.milvus.vector_repository import MilvusVectorRepository


class RAGRepository:
    """RAG（检索增强生成）仓储。

    基于 Milvus 向量仓储提供面向特定质量文档类型的语义检索功能，
    支持SOP、FMEA、8D报告等文档类型的分类搜索和混合检索。

    Attributes:
        vector_repo: Milvus 向量仓储实例。
    """

    def __init__(self, vector_repo: MilvusVectorRepository):
        """初始化 RAG 仓储。

        Args:
            vector_repo: Milvus 向量仓储实例。
        """
        self.vector_repo = vector_repo

    async def search_sop(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        """搜索标准操作程序(SOP)文档。

        Args:
            query_vector: 查询向量。
            top_k: 返回 Top-K 结果，默认5。

        Returns:
            list[dict]: SOP 文档检索结果。
        """
        return await self.vector_repo.search(query_vector, top_k=top_k, doc_type="sop")

    async def search_fmea(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        """搜索失效模式与影响分析(FMEA)文档。

        Args:
            query_vector: 查询向量。
            top_k: 返回 Top-K 结果，默认5。

        Returns:
            list[dict]: FMEA 文档检索结果。
        """
        return await self.vector_repo.search(query_vector, top_k=top_k, doc_type="fmea")

    async def search_8d(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        """搜索8D报告文档。

        Args:
            query_vector: 查询向量。
            top_k: 返回 Top-K 结果，默认5。

        Returns:
            list[dict]: 8D 报告检索结果。
        """
        return await self.vector_repo.search(query_vector, top_k=top_k, doc_type="8d")

    async def hybrid_search(
        self, query_vector: list[float],
        doc_types: list[str] | None = None,
        top_k: int = 10,
    ) -> list[dict]:
        """跨多种文档类型的混合检索。

        在多种文档类型中均匀分配检索配额，最后按相关性分数合并排序。

        Args:
            query_vector: 查询向量。
            doc_types: 文档类型列表，默认包含 sop, fmea, 8d, ipc, capa, complaints。
            top_k: 最终返回总数，默认10。

        Returns:
            list[dict]: 按相关性分数降序排列的混合检索结果。
        """
        types = doc_types or ["sop", "fmea", "8d", "ipc", "capa", "complaints"]
        per_type = max(2, top_k // len(types))
        all_results: list[dict] = []
        for dt in types:
            results = await self.vector_repo.search(query_vector, top_k=per_type, doc_type=dt)
            all_results.extend(results)
        return sorted(all_results, key=lambda x: x.get("score", 0), reverse=True)[:top_k]
