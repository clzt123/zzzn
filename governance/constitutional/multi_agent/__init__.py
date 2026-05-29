"""constitutional.multi_agent — Phase 14: Multi-Agent Constitutional Governance Framework"""
from __future__ import annotations

__version__ = "1.0.0"

from governance.constitutional.multi_agent.schemas import (
    AgentNegotiationProtocol,
    AgentBoundary,
    CollectiveDecisionTrace,
    ConflictArbitrationRecord,
    ConstitutionalInheritanceNetwork,
    MultiAgentConstitutionalCoordination,
    MultiAgentGovernanceReport,
    VerifiableGovernanceConsistency,
)

from governance.constitutional.multi_agent.coordination import MultiAgentCoordinationEngine
from governance.constitutional.multi_agent.negotiation import AgentNegotiationProtocolEngine
from governance.constitutional.multi_agent.arbitration import ConflictArbitrationEngine
from governance.constitutional.multi_agent.inheritance_network import ConstitutionalInheritanceNetworkBuilder
from governance.constitutional.multi_agent.consistency import GovernanceConsistencyVerifier
from governance.constitutional.multi_agent.boundary import AgentBoundaryEnforcer
from governance.constitutional.multi_agent.decision_trace import CollectiveDecisionTraceRecorder
from governance.constitutional.multi_agent.engine import MultiAgentGovernanceEngine, get_engine
from governance.constitutional.multi_agent.reporter import MultiAgentGovernanceReporter

__all__ = [
    # Schemas
    "AgentNegotiationProtocol",
    "AgentBoundary",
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
    "AgentBoundaryEnforcer",
    "CollectiveDecisionTraceRecorder",
    # Engine
    "MultiAgentGovernanceEngine",
    "get_engine",
    # Reporter
    "MultiAgentGovernanceReporter",
]
