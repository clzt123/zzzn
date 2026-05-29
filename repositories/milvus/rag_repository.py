"""repositories/milvus/rag_repository.py — RAG hybrid search with factory filtering"""
from repositories.milvus.vector_repository import MilvusVectorRepository


class RAGRepository:
    def __init__(self, vector_repo: MilvusVectorRepository):
        self.vector_repo = vector_repo

    async def search_sop(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        return await self.vector_repo.search(query_vector, top_k=top_k, doc_type="sop")

    async def search_fmea(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        return await self.vector_repo.search(query_vector, top_k=top_k, doc_type="fmea")

    async def search_8d(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        return await self.vector_repo.search(query_vector, top_k=top_k, doc_type="8d")

    async def hybrid_search(
        self, query_vector: list[float],
        doc_types: list[str] | None = None,
        top_k: int = 10,
    ) -> list[dict]:
        types = doc_types or ["sop", "fmea", "8d", "ipc", "capa", "complaints"]
        per_type = max(2, top_k // len(types))
        all_results: list[dict] = []
        for dt in types:
            results = await self.vector_repo.search(query_vector, top_k=per_type, doc_type=dt)
            all_results.extend(results)
        return sorted(all_results, key=lambda x: x.get("score", 0), reverse=True)[:top_k]
