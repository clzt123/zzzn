"""services/model_router.py — runtime model routing strategy"""
from dataclasses import dataclass
from configs.settings import settings


@dataclass
class ModelTarget:
    """模型路由目标，定义某个意图对应的模型和参数。

    Attributes:
        model: 模型名称（如 deepseek-chat、deepseek-reasoner、bge-m3）。
        max_tokens: 最大输出 token 数，默认 2000。
        local: 是否为本地模型（不需要调用远程 API），默认 False。
    """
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
    """模型路由器，根据意图（intent）将请求分发到合适的模型。

    通过静态路由表 MODEL_ROUTING_TABLE 映射意图到 ModelTarget，
    同时提供快捷方法获取推理模型和快速模型名称。
    """

    @staticmethod
    def route(intent: str) -> ModelTarget:
        """根据意图查找对应的模型目标。

        Args:
            intent: 意图标识符，如 "copilot.sql_query"、"rca.reasoning_chain"。

        Returns:
            ModelTarget: 对应的模型目标配置，未匹配时返回默认的 deepseek-chat。
        """
        return MODEL_ROUTING_TABLE.get(intent, ModelTarget("deepseek-chat", 2000))

    @staticmethod
    def get_reasoning_model() -> str:
        """获取推理模型名称（用于复杂推理任务）。

        Returns:
            str: 推理模型名称。
        """
        return settings.model.REASONING_MODEL

    @staticmethod
    def get_fast_model() -> str:
        """获取快速模型名称（用于低延迟场景）。

        Returns:
            str: 快速模型名称。
        """
        return settings.model.FAST_MODEL
