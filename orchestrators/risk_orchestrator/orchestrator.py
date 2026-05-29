"""RiskOrchestrator — production quality risk assessment orchestrator."""

from langgraph.graph import StateGraph

from orchestrators.base import BaseOrchestrator
from orchestrators.risk_orchestrator.graph import build_risk_graph


class RiskOrchestrator(BaseOrchestrator):
    """Orchestrator that assesses production quality risk for a given line.

    Combines SPC data, defect trends, equipment history, and FMEA
    knowledge to produce a risk assessment with preventive actions.
    """

    @property
    def name(self) -> str:
        return "risk"

    def build_graph(self) -> StateGraph:
        return build_risk_graph()
