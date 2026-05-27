"""orchestrators/rca_orchestrator/orchestrator.py — RCA Orchestrator class"""
from orchestrators.base import BaseOrchestrator
from orchestrators.rca_orchestrator.graph import build_rca_graph


class RCAOrchestrator(BaseOrchestrator):
    """Root Cause Analysis orchestrator.

    Performs 5-Why analysis with parallel context retrieval (Graph + RAG + SQL + MES),
    deep reasoning using the reasoning model, and structured synthesis into
    RCAAnalyzeResponse.
    """

    @property
    def name(self) -> str:
        return "rca"

    def build_graph(self):
        return build_rca_graph()
