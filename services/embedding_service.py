"""services/embedding_service.py — local BGE-M3 embedding service"""
from sentence_transformers import SentenceTransformer
from configs.settings import settings


class EmbeddingService:
    """嵌入服务，基于本地 BGE-M3 模型提供文本向量化功能。

    使用 sentence-transformers 库加载 BGE-M3 模型，支持查询和文档两种编码模式。

    Attributes:
        _model: SentenceTransformer 模型实例（懒加载）。
    """

    def __init__(self):
        """初始化嵌入服务。"""
        self._model: SentenceTransformer | None = None

    def _ensure_model(self) -> SentenceTransformer:
        """确保模型已加载，若未加载则从配置路径加载 BGE-M3 模型。

        Returns:
            SentenceTransformer: 已加载的模型实例。
        """
        if self._model is None:
            self._model = SentenceTransformer(
                settings.model.EMBEDDING_MODEL,
                device=settings.model.EMBEDDING_DEVICE,
            )
        return self._model

    async def encode_query(self, query: str) -> list[float]:
        """对查询文本进行向量编码（带归一化）。

        Args:
            query: 查询文本字符串。

        Returns:
            list[float]: 归一化后的查询向量。
        """
        model = self._ensure_model()
        return model.encode(query, normalize_embeddings=True).tolist()

    async def encode_documents(self, docs: list[str]) -> list[list[float]]:
        """对文档列表进行批量向量编码（带归一化）。

        Args:
            docs: 文档文本列表。

        Returns:
            list[list[float]]: 归一化后的文档向量列表，每个元素是一个向量。
        """
        model = self._ensure_model()
        return model.encode(docs, normalize_embeddings=True).tolist()
