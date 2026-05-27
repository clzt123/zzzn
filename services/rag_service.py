"""services/rag_service.py"""
from services.base import BaseService


class RAGService(BaseService):
    async def search(self, query_vector: list[float], doc_types: list[str] | None = None, top_k: int = 10) -> list[dict]:
        return await self.uow.repositories.rag.hybrid_search(query_vector, doc_types, top_k)

    async def search_sop(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        return await self.uow.repositories.rag.search_sop(query_vector, top_k)

    async def search_fmea(self, query_vector: list[float], top_k: int = 5) -> list[dict]:
        return await self.uow.repositories.rag.search_fmea(query_vector, top_k)
