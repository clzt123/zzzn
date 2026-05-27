"""repositories/milvus/vector_repository.py — Milvus vector database access"""
from pymilvus import MilvusClient, connections
from configs.settings import settings


class MilvusVectorRepository:
    COLLECTION_NAME = "quality_knowledge"

    def __init__(self, factory_id: str):
        self.factory_id = factory_id
        self._client: MilvusClient | None = None

    def _get_client(self) -> MilvusClient:
        if self._client is None:
            connections.connect(
                alias="default",
                host=settings.infra.MILVUS_HOST,
                port=settings.infra.MILVUS_PORT,
            )
            self._client = MilvusClient()
        return self._client

    def _factory_filter(self) -> str:
        return f'factory_id == "{self.factory_id}"'

    async def search(
        self, query_vector: list[float], top_k: int = 5,
        doc_type: str | None = None
    ) -> list[dict]:
        filter_expr = self._factory_filter()
        if doc_type:
            filter_expr += f' && doc_type == "{doc_type}"'
        client = self._get_client()
        results = client.search(
            collection_name=self.COLLECTION_NAME,
            data=[query_vector],
            limit=top_k,
            filter=filter_expr,
            output_fields=["doc_id", "title", "doc_type", "content", "source_path", "factory_id"],
        )
        return [hit["entity"] for hit in results[0]] if results else []

    async def insert(self, vectors: list[dict]) -> None:
        client = self._get_client()
        client.insert(collection_name=self.COLLECTION_NAME, data=vectors)
