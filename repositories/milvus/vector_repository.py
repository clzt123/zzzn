"""repositories/milvus/vector_repository.py — Milvus vector database access"""
from pymilvus import MilvusClient, connections
from configs.settings import settings


class MilvusVectorRepository:
    """Milvus 向量数据库基础仓储。

    封装 Milvus 向量数据库的连接管理和向量检索操作，
    自动应用 factory_id 过滤确保多租户数据隔离。

    Attributes:
        COLLECTION_NAME: 向量集合名称，默认为 "quality_knowledge"。
        factory_id: 工厂标识（多租户隔离）。
    """

    COLLECTION_NAME = "quality_knowledge"

    def __init__(self, factory_id: str):
        """初始化 Milvus 向量仓储。

        Args:
            factory_id: 工厂标识（多租户隔离）。
        """
        self.factory_id = factory_id
        self._client: MilvusClient | None = None

    def _get_client(self) -> MilvusClient:
        """获取或创建 Milvus 客户端连接（懒加载）。

        Returns:
            MilvusClient: Milvus 客户端实例。
        """
        if self._client is None:
            connections.connect(
                alias="default",
                host=settings.infra.MILVUS_HOST,
                port=settings.infra.MILVUS_PORT,
            )
            self._client = MilvusClient()
        return self._client

    def _factory_filter(self) -> str:
        """构建基于 factory_id 的标量过滤表达式。

        Returns:
            str: Milvus 过滤表达式字符串。
        """
        return f'factory_id == "{self.factory_id}"'

    async def search(
        self, query_vector: list[float], top_k: int = 5,
        doc_type: str | None = None
    ) -> list[dict]:
        """向量相似度搜索。

        根据查询向量在 quality_knowledge 集合中检索最相似的文档，
        自动应用 factory_id 过滤，可选按 doc_type 进一步筛选。

        Args:
            query_vector: 查询向量（embedding）。
            top_k: 返回最相似的 K 个结果，默认5。
            doc_type: 文档类型过滤（如 sop, fmea, 8d），为 None 时不限制。

        Returns:
            list[dict]: 搜索结果列表，每项包含 doc_id, title, doc_type, content 等字段。
        """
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
        """批量插入向量数据。

        Args:
            vectors: 待插入的向量数据列表，每项为包含向量字段的字典。
        """
        client = self._get_client()
        client.insert(collection_name=self.COLLECTION_NAME, data=vectors)
