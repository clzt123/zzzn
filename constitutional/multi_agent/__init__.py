"""constitutional.multi_agent — Phase 14: Multi-Agent Constitutional Governance Framework"""
from __future__ import annotations

__version__ = "1.0.0"

from constitutional.multi_agent.schemas import (
    AgentNegotiationProtocol,
    AgentSovereigntyBoundary,
    CollectiveDecisionTrace,
    ConflictArbitrationRecord,
    ConstitutionalInheritanceNetwork,
    MultiAgentConstitutionalCoordination,
    MultiAgentGovernanceReport,
    VerifiableGovernanceConsistency,
)

from constitutional.multi_agent.coordination import MultiAgentCoordinationEngine
from constitutional.multi_agent.negotiation import AgentNegotiationProtocolEngine
from constitutional.multi_agent.arbitration import ConflictArbitrationEngine
from constitutional.multi_agent.inheritance_network import ConstitutionalInheritanceNetworkBuilder
from constitutional.multi_agent.consistency import GovernanceConsistencyVerifier
from constitutional.multi_agent.sovereignty import AgentSovereigntyBoundaryEnforcer
from constitutional.multi_agent.decision_trace import CollectiveDecisionTraceRecorder
from constitutional.multi_agent.engine import MultiAgentGovernanceEngine, get_engine
from constitutional.multi_agent.reporter import MultiAgentGovernanceReporter

__all__ = [
    # Schemas
    "AgentNegotiationProtocol",
    "AgentSovereigntyBoundary",
    "CollectiveDecisionTrace",
    "ConflictArbitrationRecord",
    "ConstitutionalInheritanceNetwork",
    "MultiAgentConstitutionalCoordination",
    "MultiAgentGovernanceReport",
    "VerifiableGovernanceConsistency",
    # Components
    "MultiAgentCoordinationEngine",
    "AgentNegotiationProtocolEngine",
    "ConflictArbitrationEngine",
    "ConstitutionalInheritanceNetworkBuilder",
    "GovernanceConsistencyVerifier",
    "AgentSovereigntyBoundaryEnforcer",
    "CollectiveDecisionTraceRecorder",
    # Engine
    "MultiAgentGovernanceEngine",
    "get_engine",
    # Reporter
    "MultiAgentGovernanceReporter",
]
