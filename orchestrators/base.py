"""编排器基类模块。

提供所有编排器的抽象基类 BaseOrchestrator，基于 LangGraph 实现工作流编排。
每个编排器都是一个 LangGraph 工作流，子类需定义名称和图构建逻辑。
"""

import time
import uuid
from typing import Any, AsyncIterator

from langgraph.graph import StateGraph

from services.llm_service import LLMService
from services.model_router import ModelRouter
from tools.registry import ToolExecutionContext


class BaseOrchestrator:
    """所有编排器的抽象基类。

    每个编排器都是基于 LangGraph 的工作流。子类需要定义以下内容：
    - name: 编排器唯一标识符
    - build_graph(): 构建包含节点和边的 StateGraph

    Attributes:
        llm: LLM 服务实例，用于调用大语言模型。
        router: 模型路由器，用于根据任务选择合适的模型。
        graph: 未编译的 StateGraph 实例。
        _compiled: 编译后的可执行图，由 run/run_stream 懒初始化。
    """

    def __init__(self, llm_service: LLMService, model_router: ModelRouter):
        """初始化编排器。

        Args:
            llm_service: LLM 服务实例。
            model_router: 模型路由器实例。
        """
        self.llm = llm_service
        self.router = model_router
        self.graph: StateGraph | None = None
        self._compiled = None

    @property
    def name(self) -> str:
        """编排器唯一标识符。

        Returns:
            编排器名称字符串。

        Raises:
            NotImplementedError: 子类必须实现此属性。
        """
        raise NotImplementedError("Subclasses must define name")

    def build_graph(self) -> StateGraph:
        """构建 LangGraph 工作流图。

        Returns:
            未编译的 StateGraph 实例。

        Raises:
            NotImplementedError: 子类必须实现此方法。
        """
        raise NotImplementedError("Subclasses must implement build_graph()")

    async def run(self, initial_state: dict, context: ToolExecutionContext) -> dict:
        """同步执行图工作流（等待完成）。

        首次调用时自动构建和编译图，后续调用复用已编译的图。

        Args:
            initial_state: 初始状态字典，包含工作流所需的输入字段。
            context: 工具执行上下文，包含用户和工厂信息。

        Returns:
            包含执行结果和 _metadata（编排器名称、延迟、运行 ID）的字典。
        """
        if self._compiled is None:
            self.graph = self.build_graph()
            self._compiled = self.graph.compile()

        start = time.perf_counter()
        config = {
            "configurable": {
                "context": context,
                "llm_service": self.llm,
                "model_router": self.router,
            }
        }

        result = await self._compiled.ainvoke(initial_state, config=config)

        result["_metadata"] = {
            "orchestrator": self.name,
            "latency_ms": round((time.perf_counter() - start) * 1000, 2),
            "run_id": str(uuid.uuid4()),
        }
        return result

    async def run_stream(
        self, initial_state: dict, context: ToolExecutionContext
    ) -> AsyncIterator[dict]:
        """执行图工作流并以流式方式输出事件。

        首次调用时自动构建和编译图，后续调用复用已编译的图。

        Args:
            initial_state: 初始状态字典，包含工作流所需的输入字段。
            context: 工具执行上下文，包含用户和工厂信息。

        Yields:
            图执行过程中产生的 LangGraph 事件字典。
        """
        if self._compiled is None:
            self.graph = self.build_graph()
            self._compiled = self.graph.compile()

        config = {
            "configurable": {
                "context": context,
                "llm_service": self.llm,
                "model_router": self.router,
            }
        }

        async for event in self._compiled.astream_events(
            initial_state, config=config, version="v2"
        ):
            yield event

    def reset(self) -> None:
        """重置已编译的图，用于测试不同图配置的场景。

        清除缓存的图和编译结果，下次调用 run/run_stream 时将重新构建。
        """
        self.graph = None
        self._compiled = None
