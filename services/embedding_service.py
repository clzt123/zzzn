"""services/embedding_service.py — local BGE-M3 embedding service"""
from sentence_transformers import SentenceTransformer
from configs.settings import settings


class EmbeddingService:
    def __init__(self):
        self._model: SentenceTransformer | None = None

    def _ensure_model(self) -> SentenceTransformer:
        if self._model is None:
            self._model = SentenceTransformer(
                settings.model.EMBEDDING_MODEL,
                device=settings.model.EMBEDDING_DEVICE,
            )
        return self._model

    async def encode_query(self, query: str) -> list[float]:
        model = self._ensure_model()
        return model.encode(query, normalize_embeddings=True).tolist()

    async def encode_documents(self, docs: list[str]) -> list[list[float]]:
        model = self._ensure_model()
        return model.encode(docs, normalize_embeddings=True).tolist()
