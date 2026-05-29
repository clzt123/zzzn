"""orchestrators/base.py — BaseOrchestrator with LangGraph integration"""
import time
import uuid
from typing import Any, AsyncIterator

from langgraph.graph import StateGraph

from services.llm_service import LLMService
from services.model_router import ModelRouter
from tools.registry import ToolExecutionContext


class BaseOrchestrator:
    """Base class for all orchestrators.

    Each orchestrator is a LangGraph workflow. Subclasses define:
    - name: unique orchestrator identifier
    - build_graph(): construct the StateGraph with nodes and edges
    """

    def __init__(self, llm_service: LLMService, model_router: ModelRouter):
        self.llm = llm_service
        self.router = model_router
        self.graph: StateGraph | None = None
        self._compiled = None

    @property
    def name(self) -> str:
        raise NotImplementedError("Subclasses must define name")

    def build_graph(self) -> StateGraph:
        raise NotImplementedError("Subclasses must implement build_graph()")

    async def run(self, initial_state: dict, context: ToolExecutionContext) -> dict:
        """Execute the graph synchronously (awaits completion)."""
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
        """Execute the graph and stream events as they occur."""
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
        """Reset compiled graph — useful for testing with different graph configurations."""
        self.graph = None
        self._compiled = None
