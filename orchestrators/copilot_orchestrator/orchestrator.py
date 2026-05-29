"""orchestrators/copilot_orchestrator/orchestrator.py — CopilotOrchestrator"""

from langgraph.graph import StateGraph

from orchestrators.base import BaseOrchestrator
from orchestrators.copilot_orchestrator.graph import build_copilot_graph


class CopilotOrchestrator(BaseOrchestrator):
    """Central conversational agent for the Quality AI Copilot.

    Detects user intent, routes to appropriate handlers (SQL queries, Cypher
    graph traversals, RAG knowledge search, or delegates to sub-orchestrators
    like RCA/Risk/Trace/Report), and produces chat responses.
    """

    @property
    def name(self) -> str:
        return "copilot"

    def build_graph(self) -> StateGraph:
        return build_copilot_graph()
