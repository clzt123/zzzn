"""MultiAgentGovernanceEngine — singleton orchestrator for multi-agent constitutional governance."""
from __future__ import annotations

import threading
from datetime import datetime
from typing import Any, Optional
from uuid import uuid4

from governance.constitutional.multi_agent.coordination import MultiAgentCoordinationEngine
from governance.constitutional.multi_agent.negotiation import AgentNegotiationProtocolEngine
from governance.constitutional.multi_agent.arbitration import ConflictArbitrationEngine
from governance.constitutional.multi_agent.inheritance_network import ConstitutionalInheritanceNetworkBuilder
from governance.constitutional.multi_agent.consistency import GovernanceConsistencyVerifier
from governance.constitutional.multi_agent.boundary import AgentBoundaryEnforcer
from governance.constitutional.multi_agent.decision_trace import CollectiveDecisionTraceRecorder
from governance.constitutional.multi_agent.schemas import MultiAgentGovernanceReport


class MultiAgentGovernanceEngine:
    """Singleton orchestrator composing all 7 multi-agent governance components.

    Uses double-checked locking for thread-safe singleton instantiation.
    """

    _instance: Optional[MultiAgentGovernanceEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._coordination: MultiAgentCoordinationEngine = MultiAgentCoordinationEngine()
        self._negotiation: AgentNegotiationProtocolEngine = AgentNegotiationProtocolEngine()
        self._arbitration: ConflictArbitrationEngine = ConflictArbitrationEngine()
        self._inheritance: ConstitutionalInheritanceNetworkBuilder = ConstitutionalInheritanceNetworkBuilder()
        self._consistency: GovernanceConsistencyVerifier = GovernanceConsistencyVerifier()
        self._boundary: AgentBoundaryEnforcer = AgentBoundaryEnforcer()
        self._decision_trace: CollectiveDecisionTraceRecorder = CollectiveDecisionTraceRecorder()

    def __new__(cls) -> MultiAgentGovernanceEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    @classmethod
    def get_instance(cls) -> MultiAgentGovernanceEngine:
        return cls()

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any]) -> MultiAgentGovernanceReport:
        """Run a full multi-agent governance assessment across all 7 components.

        Parameters
        ----------
        data : dict
            Top-level keys:
            - coordination : dict
            - negotiation : dict
            - arbitration : dict
            - inheritance_network : dict
            - consistency : dict
            - boundary : dict
            - decision_trace : dict

        Returns
        -------
        MultiAgentGovernanceReport
        """
        # 1. Coordination
        coord_raw = self._coordination.run(data.get("coordination"))
        coordination = self._coordination.to_schema(coord_raw)

        # 2. Negotiation
        nego_raw = self._negotiation.run(data.get("negotiation"))
        negotiation = self._negotiation.to_schema(nego_raw)

        # 3. Arbitration
        arbi_raw = self._arbitration.run(data.get("arbitration"))
        arbitration = self._arbitration.to_schema(arbi_raw)

        # 4. Inheritance Network
        inher_raw = self._inheritance.run(data.get("inheritance_network"))
        inheritance_network = self._inheritance.to_schema(inher_raw)

        # 5. Consistency
        consis_raw = self._consistency.run(data.get("consistency"))
        consistency = self._consistency.to_schema(consis_raw)

        # 6. Boundary
        boundary_raw = self._boundary.run(data.get("boundary"))
        boundary = self._boundary.to_schema(boundary_raw)

        # 7. Decision Trace
        dt_raw = self._decision_trace.run(data.get("decision_trace"))
        decision_trace = self._decision_trace.to_schema(dt_raw)

        # Compute overall score: mean of 7 component scores
        coordination_score = coordination.coordination_effectiveness
        negotiation_score = negotiation.compromise_score
        arbitration_score = arbitration.arbitration_confidence
        inheritance_score = inheritance_network.network_coherence
        consistency_score = consistency.consistency_score
        boundary_score = boundary.boundary_enforcement_level

        # Decision trace: votes_for / total, or 0.0 if total is 0
        total_votes = decision_trace.votes_for + decision_trace.votes_against + decision_trace.abstentions
        decision_score = round(decision_trace.votes_for / total_votes, 4) if total_votes > 0 else 0.0

        overall_score: float = round(
            (
                coordination_score
                + negotiation_score
                + arbitration_score
                + inheritance_score
                + consistency_score
                + boundary_score
                + decision_score
            )
            / 7.0,
            4,
        )

        # Build report ID: CMA-YYYYMMDD-HHMMSS-xxxxxxxx
        now = datetime.utcnow()
        report_id = f"CMA-{now.strftime('%Y%m%d')}-{now.strftime('%H%M%S')}-{uuid4().hex[:8]}"

        return MultiAgentGovernanceReport(
            report_id=report_id,
            coordination=coordination,
            negotiation=negotiation,
            arbitration=arbitration,
            inheritance_network=inheritance_network,
            consistency=consistency,
            boundary=boundary,
            decision_trace=decision_trace,
            overall_multi_agent_score=overall_score,
            summary=f"Multi-agent governance assessment completed. Score: {overall_score}.",
            generated_at=now,
        )


def get_engine() -> MultiAgentGovernanceEngine:
    return MultiAgentGovernanceEngine()
