"""services/model_router.py — runtime model routing strategy"""
from dataclasses import dataclass
from configs.settings import settings


@dataclass
class ModelTarget:
    model: str
    max_tokens: int = 2000
    local: bool = False


MODEL_ROUTING_TABLE: dict[str, ModelTarget] = {
    "copilot.sql_query": ModelTarget("deepseek-chat", 1000),
    "copilot.rag_search": ModelTarget("deepseek-chat", 1500),
    "copilot.general_qa": ModelTarget("deepseek-chat", 2000),
    "rca.reasoning_chain": ModelTarget("deepseek-reasoner", 4000),
    "rca.synthesize": ModelTarget("deepseek-chat", 2000),
    "risk.level_assessment": ModelTarget("deepseek-reasoner", 2000),
    "risk.alert_explanation": ModelTarget("deepseek-chat", 1000),
    "report.generate": ModelTarget("deepseek-chat", 8000),
    "embedding.document": ModelTarget("bge-m3", 512, local=True),
    "embedding.query": ModelTarget("bge-m3", 128, local=True),
    "rerank.cross_encoder": ModelTarget("bge-reranker-v2-m3", local=True),
}


class ModelRouter:
    @staticmethod
    def route(intent: str) -> ModelTarget:
        return MODEL_ROUTING_TABLE.get(intent, ModelTarget("deepseek-chat", 2000))

    @staticmethod
    def get_reasoning_model() -> str:
        return settings.model.REASONING_MODEL

    @staticmethod
    def get_fast_model() -> str:
        return settings.model.FAST_MODEL
