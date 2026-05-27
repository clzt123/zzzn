"""orchestrators/trace_orchestrator/orchestrator.py — TraceOrchestrator class"""

from langgraph.graph import StateGraph

from orchestrators.base import BaseOrchestrator
from orchestrators.trace_orchestrator.graph import build_trace_graph


class TraceOrchestrator(BaseOrchestrator):
    """Orchestrator for material batch traceability and impact analysis.

    Traverses the Neo4j production knowledge graph to trace a material batch
    through BOM, identify impacted work orders, enrich with MES data, and
    produce a containment risk analysis with recommended actions.
    """

    @property
    def name(self) -> str:
        return "trace"

    def build_graph(self) -> StateGraph:
        return build_trace_graph()
