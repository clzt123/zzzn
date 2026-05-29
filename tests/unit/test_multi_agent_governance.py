"""Unit tests for the constitutional/multi_agent package — 45+ tests covering all components."""
from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import pytest

# Ensure the project root is importable
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ==============================================================================
# Schema tests (16)
# ==============================================================================


class TestMultiAgentConstitutionalCoordinationSchema:
    def test_defaults(self) -> None:
        from governance.constitutional.multi_agent.schemas import MultiAgentConstitutionalCoordination

        obj = MultiAgentConstitutionalCoordination()
        assert obj.coordination_id.startswith("CMA-CO-")
        assert obj.participating_agents == []
        assert obj.coordination_protocol == ""
        assert obj.consensus_threshold == 0.0
        assert obj.current_consensus_level == 0.0
        assert obj.voting_round == 0
        assert obj.deadlock_detected is False
        assert obj.coordination_effectiveness == 0.0
        assert obj.coordination_hash == ""

    def test_custom_values(self) -> None:
        from governance.constitutional.multi_agent.schemas import MultiAgentConstitutionalCoordination

        obj = MultiAgentConstitutionalCoordination(
            coordination_protocol="majority_vote",
            consensus_threshold=0.66,
            current_consensus_level=0.75,
            voting_round=3,
            deadlock_detected=True,
            coordination_effectiveness=0.85,
            coordination_hash="abc123",
        )
        assert obj.coordination_protocol == "majority_vote"
        assert obj.consensus_threshold == 0.66
        assert obj.current_consensus_level == 0.75
        assert obj.voting_round == 3
        assert obj.deadlock_detected is True
        assert obj.coordination_effectiveness == 0.85
        assert obj.coordination_hash == "abc123"


class TestAgentNegotiationProtocolSchema:
    def test_defaults(self) -> None:
        from governance.constitutional.multi_agent.schemas import AgentNegotiationProtocol

        obj = AgentNegotiationProtocol()
        assert obj.negotiation_id.startswith("CMA-NG-")
        assert obj.initiating_agent == ""
        assert obj.target_agent == ""
        assert obj.proposal_summary == ""
        assert obj.counter_proposals == []
        assert obj.accepted is False
        assert obj.negotiation_rounds == 0
        assert obj.compromise_score == 0.0
        assert obj.negotiation_hash == ""

    def test_custom_values(self) -> None:
        from governance.constitutional.multi_agent.schemas import AgentNegotiationProtocol

        obj = AgentNegotiationProtocol(
            initiating_agent="AgentA",
            target_agent="AgentB",
            proposal_summary="Share resources",
            counter_proposals=["Shared computing"],
            accepted=True,
            negotiation_rounds=4,
            compromise_score=0.9,
            negotiation_hash="def456",
        )
        assert obj.initiating_agent == "AgentA"
        assert obj.target_agent == "AgentB"
        assert obj.proposal_summary == "Share resources"
        assert obj.counter_proposals == ["Shared computing"]
        assert obj.accepted is True
        assert obj.negotiation_rounds == 4
        assert obj.compromise_score == 0.9
        assert obj.negotiation_hash == "def456"


class TestConflictArbitrationRecordSchema:
    def test_defaults(self) -> None:
        from governance.constitutional.multi_agent.schemas import ConflictArbitrationRecord

        obj = ConflictArbitrationRecord()
        assert obj.arbitration_id.startswith("CMA-AR-")
        assert obj.conflicting_agents == []
        assert obj.conflict_type == ""
        assert obj.arbitration_rule_applied == ""
        assert obj.resolution_accepted is False
        assert obj.appeal_count == 0
        assert obj.arbitration_confidence == 0.0
        assert obj.precedent_cited == []
        assert obj.arbitration_hash == ""

    def test_custom_values(self) -> None:
        from governance.constitutional.multi_agent.schemas import ConflictArbitrationRecord

        obj = ConflictArbitrationRecord(
            conflicting_agents=["AgentA", "AgentB"],
            conflict_type="resource_allocation",
            arbitration_rule_applied="priority_based",
            resolution_accepted=True,
            appeal_count=1,
            arbitration_confidence=0.92,
            precedent_cited=["PrecedentX"],
            arbitration_hash="arb789",
        )
        assert obj.conflicting_agents == ["AgentA", "AgentB"]
        assert obj.conflict_type == "resource_allocation"
        assert obj.arbitration_rule_applied == "priority_based"
        assert obj.resolution_accepted is True
        assert obj.appeal_count == 1
        assert obj.arbitration_confidence == 0.92
        assert obj.precedent_cited == ["PrecedentX"]
        assert obj.arbitration_hash == "arb789"


class TestConstitutionalInheritanceNetworkSchema:
    def test_defaults(self) -> None:
        from governance.constitutional.multi_agent.schemas import ConstitutionalInheritanceNetwork

        obj = ConstitutionalInheritanceNetwork()
        assert obj.network_id.startswith("CMA-CI-")
        assert obj.root_constitution_id == ""
        assert obj.inherited_constitutions == []
        assert obj.inheritance_depth == 0
        assert obj.amendment_propagation_status == ""
        assert obj.fork_count == 0
        assert obj.merge_count == 0
        assert obj.network_coherence == 0.0
        assert obj.network_hash == ""

    def test_custom_values(self) -> None:
        from governance.constitutional.multi_agent.schemas import ConstitutionalInheritanceNetwork

        obj = ConstitutionalInheritanceNetwork(
            root_constitution_id="CONST-001",
            inherited_constitutions=["CONST-002", "CONST-003"],
            inheritance_depth=2,
            amendment_propagation_status="propagated",
            fork_count=1,
            merge_count=0,
            network_coherence=0.78,
            network_hash="net101",
        )
        assert obj.root_constitution_id == "CONST-001"
        assert obj.inherited_constitutions == ["CONST-002", "CONST-003"]
        assert obj.inheritance_depth == 2
        assert obj.amendment_propagation_status == "propagated"
        assert obj.fork_count == 1
        assert obj.merge_count == 0
        assert obj.network_coherence == 0.78
        assert obj.network_hash == "net101"


class TestVerifiableGovernanceConsistencySchema:
    def test_defaults(self) -> None:
        from governance.constitutional.multi_agent.schemas import VerifiableGovernanceConsistency

        obj = VerifiableGovernanceConsistency()
        assert obj.consistency_id.startswith("CMA-VC-")
        assert obj.governance_domains == []
        assert obj.consistency_score == 0.0
        assert obj.violation_count == 0
        assert obj.cross_referenced_articles == []
        assert obj.verification_method == ""
        assert obj.audit_trail_complete is False
        assert obj.zk_proof_hash == ""
        assert obj.consistency_hash == ""

    def test_custom_values(self) -> None:
        from governance.constitutional.multi_agent.schemas import VerifiableGovernanceConsistency

        obj = VerifiableGovernanceConsistency(
            governance_domains=["privacy", "security"],
            consistency_score=0.95,
            violation_count=1,
            cross_referenced_articles=["Art1", "Art5"],
            verification_method="zero_knowledge",
            audit_trail_complete=True,
            zk_proof_hash="zk_proof_abc",
            consistency_hash="cons_hash_123",
        )
        assert obj.governance_domains == ["privacy", "security"]
        assert obj.consistency_score == 0.95
        assert obj.violation_count == 1
        assert obj.cross_referenced_articles == ["Art1", "Art5"]
        assert obj.verification_method == "zero_knowledge"
        assert obj.audit_trail_complete is True
        assert obj.zk_proof_hash == "zk_proof_abc"
        assert obj.consistency_hash == "cons_hash_123"


class TestAgentBoundarySchema:
    def test_defaults(self) -> None:
        from governance.constitutional.multi_agent.schemas import AgentBoundary

        obj = AgentBoundary()
        assert obj.boundary_id.startswith("CMA-SB-")
        assert obj.agent_identifier == ""
        assert obj.boundary_domain == ""
        assert obj.boundary_rules == []
        assert obj.intrusion_detected is False
        assert obj.boundary_violation_count == 0
        assert obj.boundary_enforcement_level == 0.0
        assert obj.cross_boundary_requests == 0
        assert obj.boundary_hash == ""

    def test_custom_values(self) -> None:
        from governance.constitutional.multi_agent.schemas import AgentBoundary

        obj = AgentBoundary(
            agent_identifier="Agent1",
            boundary_domain="data_access",
            boundary_rules=["no_read", "no_write"],
            intrusion_detected=True,
            boundary_violation_count=3,
            boundary_enforcement_level=0.7,
            cross_boundary_requests=5,
            boundary_hash="bound123",
        )
        assert obj.agent_identifier == "Agent1"
        assert obj.boundary_domain == "data_access"
        assert obj.boundary_rules == ["no_read", "no_write"]
        assert obj.intrusion_detected is True
        assert obj.boundary_violation_count == 3
        assert obj.boundary_enforcement_level == 0.7
        assert obj.cross_boundary_requests == 5
        assert obj.boundary_hash == "bound123"


class TestCollectiveDecisionTraceSchema:
    def test_defaults(self) -> None:
        from governance.constitutional.multi_agent.schemas import CollectiveDecisionTrace

        obj = CollectiveDecisionTrace()
        assert obj.trace_id.startswith("CMA-CD-")
        assert obj.decision_topic == ""
        assert obj.voting_agents == []
        assert obj.votes_for == 0
        assert obj.votes_against == 0
        assert obj.abstentions == 0
        assert obj.decision_rationale == ""
        assert obj.decision_timestamp == ""
        assert obj.trace_hash == ""

    def test_custom_values(self) -> None:
        from governance.constitutional.multi_agent.schemas import CollectiveDecisionTrace

        obj = CollectiveDecisionTrace(
            decision_topic="Budget Allocation",
            voting_agents=["A", "B", "C"],
            votes_for=2,
            votes_against=1,
            abstentions=0,
            decision_rationale="Majority rule",
            decision_timestamp="2026-05-27T10:00:00",
            trace_hash="trace789",
        )
        assert obj.decision_topic == "Budget Allocation"
        assert obj.voting_agents == ["A", "B", "C"]
        assert obj.votes_for == 2
        assert obj.votes_against == 1
        assert obj.abstentions == 0
        assert obj.decision_rationale == "Majority rule"
        assert obj.decision_timestamp == "2026-05-27T10:00:00"
        assert obj.trace_hash == "trace789"


class TestMultiAgentGovernanceReportSchema:
    def test_defaults(self) -> None:
        from governance.constitutional.multi_agent.schemas import MultiAgentGovernanceReport

        obj = MultiAgentGovernanceReport()
        assert obj.report_id == ""
        assert obj.coordination is None
        assert obj.negotiation is None
        assert obj.arbitration is None
        assert obj.inheritance_network is None
        assert obj.consistency is None
        assert obj.boundary is None
        assert obj.decision_trace is None
        assert obj.overall_multi_agent_score == 0.0
        assert obj.summary == ""
        assert isinstance(obj.generated_at, datetime)

    def test_custom_values(self) -> None:
        from governance.constitutional.multi_agent.schemas import MultiAgentGovernanceReport

        obj = MultiAgentGovernanceReport(
            report_id="CMA-20260527-120000-abc12345",
            overall_multi_agent_score=0.82,
            summary="All multi-agent checks passed.",
        )
        assert obj.report_id == "CMA-20260527-120000-abc12345"
        assert obj.overall_multi_agent_score == 0.82
        assert obj.summary == "All multi-agent checks passed."


# ==============================================================================
# Coordination Engine (4)
# ==============================================================================


class TestCoordinationEngine:
    def test_run_none_returns_defaults(self) -> None:
        from governance.constitutional.multi_agent.coordination import MultiAgentCoordinationEngine

        engine = MultiAgentCoordinationEngine()
        result = engine.run(None)
        assert result["participating_agents"] == []
        assert result["coordination_protocol"] == ""
        assert result["consensus_threshold"] == 0.0
        assert result["current_consensus_level"] == 0.0
        assert result["voting_round"] == 0
        assert result["deadlock_detected"] is False
        assert result["coordination_effectiveness"] == 0.0
        assert result["coordination_hash"] == ""

    def test_run_with_data(self) -> None:
        from governance.constitutional.multi_agent.coordination import MultiAgentCoordinationEngine

        engine = MultiAgentCoordinationEngine()
        result = engine.run({
            "participating_agents": ["Agent1", "Agent2"],
            "coordination_protocol": "consensus",
            "consensus_threshold": 0.8,
            "current_consensus_level": 0.75,
            "voting_round": 2,
            "coordination_effectiveness": 0.6,
        })
        assert result["participating_agents"] == ["Agent1", "Agent2"]
        assert result["coordination_protocol"] == "consensus"
        assert result["consensus_threshold"] == 0.8
        assert result["current_consensus_level"] == 0.75
        assert result["voting_round"] == 2
        assert result["deadlock_detected"] is True  # below threshold
        assert len(result["coordination_hash"]) == 64

    def test_clamping_scores(self) -> None:
        from governance.constitutional.multi_agent.coordination import MultiAgentCoordinationEngine

        engine = MultiAgentCoordinationEngine()
        result = engine.run({
            "consensus_threshold": 1.5,
            "current_consensus_level": -0.3,
            "coordination_effectiveness": 2.0,
        })
        assert result["consensus_threshold"] == 1.0
        assert result["current_consensus_level"] == 0.0
        assert result["coordination_effectiveness"] == 1.0

    def test_to_schema(self) -> None:
        from governance.constitutional.multi_agent.coordination import MultiAgentCoordinationEngine
        from governance.constitutional.multi_agent.schemas import MultiAgentConstitutionalCoordination

        engine = MultiAgentCoordinationEngine()
        result = engine.run({
            "participating_agents": ["A"],
            "coordination_protocol": "unanimous",
        })
        schema = engine.to_schema(result)
        assert isinstance(schema, MultiAgentConstitutionalCoordination)
        assert schema.participating_agents == ["A"]
        assert schema.coordination_protocol == "unanimous"


# ==============================================================================
# Negotiation Engine (4)
# ==============================================================================


class TestNegotiationEngine:
    def test_run_none_returns_defaults(self) -> None:
        from governance.constitutional.multi_agent.negotiation import AgentNegotiationProtocolEngine

        engine = AgentNegotiationProtocolEngine()
        result = engine.run(None)
        assert result["initiating_agent"] == ""
        assert result["target_agent"] == ""
        assert result["proposal_summary"] == ""
        assert result["counter_proposals"] == []
        assert result["accepted"] is False
        assert result["negotiation_rounds"] == 0
        assert result["compromise_score"] == 0.0
        assert result["negotiation_hash"] == ""

    def test_run_with_data(self) -> None:
        from governance.constitutional.multi_agent.negotiation import AgentNegotiationProtocolEngine

        engine = AgentNegotiationProtocolEngine()
        result = engine.run({
            "initiating_agent": "Agent1",
            "target_agent": "Agent2",
            "proposal_summary": "Merge queues",
            "counter_proposals": ["Pool resources"],
            "negotiation_rounds": 3,
            "compromise_score": 0.85,
        })
        assert result["initiating_agent"] == "Agent1"
        assert result["target_agent"] == "Agent2"
        assert result["accepted"] is True  # auto-accept
        assert result["compromise_score"] == 0.85
        assert len(result["negotiation_hash"]) == 64

    def test_clamping_scores(self) -> None:
        from governance.constitutional.multi_agent.negotiation import AgentNegotiationProtocolEngine

        engine = AgentNegotiationProtocolEngine()
        result = engine.run({"compromise_score": 1.5})
        assert result["compromise_score"] == 1.0

    def test_to_schema(self) -> None:
        from governance.constitutional.multi_agent.negotiation import AgentNegotiationProtocolEngine
        from governance.constitutional.multi_agent.schemas import AgentNegotiationProtocol

        engine = AgentNegotiationProtocolEngine()
        result = engine.run({"initiating_agent": "A", "target_agent": "B"})
        schema = engine.to_schema(result)
        assert isinstance(schema, AgentNegotiationProtocol)
        assert schema.initiating_agent == "A"


# ==============================================================================
# Arbitration Engine (4)
# ==============================================================================


class TestArbitrationEngine:
    def test_run_none_returns_defaults(self) -> None:
        from governance.constitutional.multi_agent.arbitration import ConflictArbitrationEngine

        engine = ConflictArbitrationEngine()
        result = engine.run(None)
        assert result["conflicting_agents"] == []
        assert result["conflict_type"] == ""
        assert result["arbitration_rule_applied"] == ""
        assert result["resolution_accepted"] is False
        assert result["appeal_count"] == 0
        assert result["arbitration_confidence"] == 0.0
        assert result["precedent_cited"] == []
        assert result["arbitration_hash"] == ""

    def test_run_with_data(self) -> None:
        from governance.constitutional.multi_agent.arbitration import ConflictArbitrationEngine

        engine = ConflictArbitrationEngine()
        result = engine.run({
            "conflicting_agents": ["AgentX", "AgentY"],
            "conflict_type": "priority",
            "arbitration_rule_applied": "seniority",
            "arbitration_confidence": 0.95,
            "precedent_cited": ["Case42"],
        })
        assert result["conflicting_agents"] == ["AgentX", "AgentY"]
        assert result["conflict_type"] == "priority"
        assert result["resolution_accepted"] is True  # auto-accept
        assert result["arbitration_confidence"] == 0.95
        assert len(result["arbitration_hash"]) == 64

    def test_clamping_scores(self) -> None:
        from governance.constitutional.multi_agent.arbitration import ConflictArbitrationEngine

        engine = ConflictArbitrationEngine()
        result = engine.run({"arbitration_confidence": -0.5})
        assert result["arbitration_confidence"] == 0.0

    def test_to_schema(self) -> None:
        from governance.constitutional.multi_agent.arbitration import ConflictArbitrationEngine
        from governance.constitutional.multi_agent.schemas import ConflictArbitrationRecord

        engine = ConflictArbitrationEngine()
        result = engine.run({"conflicting_agents": ["A", "B"], "conflict_type": "scope"})
        schema = engine.to_schema(result)
        assert isinstance(schema, ConflictArbitrationRecord)
        assert schema.conflict_type == "scope"


# ==============================================================================
# Inheritance Network Builder (4)
# ==============================================================================


class TestInheritanceNetworkBuilder:
    def test_run_none_returns_defaults(self) -> None:
        from governance.constitutional.multi_agent.inheritance_network import ConstitutionalInheritanceNetworkBuilder

        engine = ConstitutionalInheritanceNetworkBuilder()
        result = engine.run(None)
        assert result["root_constitution_id"] == ""
        assert result["inherited_constitutions"] == []
        assert result["inheritance_depth"] == 0
        assert result["amendment_propagation_status"] == ""
        assert result["fork_count"] == 0
        assert result["merge_count"] == 0
        assert result["network_coherence"] == 0.0
        assert result["network_hash"] == ""

    def test_run_with_data(self) -> None:
        from governance.constitutional.multi_agent.inheritance_network import ConstitutionalInheritanceNetworkBuilder

        engine = ConstitutionalInheritanceNetworkBuilder()
        result = engine.run({
            "root_constitution_id": "CONST-ROOT",
            "inherited_constitutions": ["CONST-1"],
            "inheritance_depth": 1,
            "network_coherence": 0.75,
            "fork_count": 2,
            "merge_count": 1,
        })
        assert result["root_constitution_id"] == "CONST-ROOT"
        assert result["inheritance_depth"] == 1
        assert result["amendment_propagation_status"] == "propagated"
        assert result["network_coherence"] == 0.75
        assert len(result["network_hash"]) == 64

    def test_clamping_scores(self) -> None:
        from governance.constitutional.multi_agent.inheritance_network import ConstitutionalInheritanceNetworkBuilder

        engine = ConstitutionalInheritanceNetworkBuilder()
        result = engine.run({"network_coherence": 2.5})
        assert result["network_coherence"] == 1.0

    def test_to_schema(self) -> None:
        from governance.constitutional.multi_agent.inheritance_network import ConstitutionalInheritanceNetworkBuilder
        from governance.constitutional.multi_agent.schemas import ConstitutionalInheritanceNetwork

        engine = ConstitutionalInheritanceNetworkBuilder()
        result = engine.run({"root_constitution_id": "ROOT"})
        schema = engine.to_schema(result)
        assert isinstance(schema, ConstitutionalInheritanceNetwork)
        assert schema.root_constitution_id == "ROOT"


# ==============================================================================
# Governance Consistency Verifier (4)
# ==============================================================================


class TestGovernanceConsistencyVerifier:
    def test_run_none_returns_defaults(self) -> None:
        from governance.constitutional.multi_agent.consistency import GovernanceConsistencyVerifier

        engine = GovernanceConsistencyVerifier()
        result = engine.run(None)
        assert result["governance_domains"] == []
        assert result["consistency_score"] == 0.0
        assert result["violation_count"] == 0
        assert result["cross_referenced_articles"] == []
        assert result["verification_method"] == ""
        assert result["audit_trail_complete"] is False
        assert result["zk_proof_hash"] == ""
        assert result["consistency_hash"] == ""

    def test_run_with_data(self) -> None:
        from governance.constitutional.multi_agent.consistency import GovernanceConsistencyVerifier

        engine = GovernanceConsistencyVerifier()
        result = engine.run({
            "governance_domains": ["privacy", "transparency"],
            "consistency_score": 0.88,
            "violation_count": 2,
            "cross_referenced_articles": ["Art.1", "Art.3"],
            "verification_method": "zk-STARK",
            "audit_trail_complete": True,
        })
        assert result["governance_domains"] == ["privacy", "transparency"]
        assert result["consistency_score"] == 0.88
        assert result["violation_count"] == 2
        assert len(result["zk_proof_hash"]) == 64
        assert len(result["consistency_hash"]) == 64

    def test_clamping_scores(self) -> None:
        from governance.constitutional.multi_agent.consistency import GovernanceConsistencyVerifier

        engine = GovernanceConsistencyVerifier()
        result = engine.run({"consistency_score": 1.5})
        assert result["consistency_score"] == 1.0

    def test_to_schema(self) -> None:
        from governance.constitutional.multi_agent.consistency import GovernanceConsistencyVerifier
        from governance.constitutional.multi_agent.schemas import VerifiableGovernanceConsistency

        engine = GovernanceConsistencyVerifier()
        result = engine.run({"governance_domains": ["domain1"]})
        schema = engine.to_schema(result)
        assert isinstance(schema, VerifiableGovernanceConsistency)
        assert schema.governance_domains == ["domain1"]


# ==============================================================================
# Boundary Enforcer (4)
# ==============================================================================


class TestBoundaryEnforcer:
    def test_run_none_returns_defaults(self) -> None:
        from governance.constitutional.multi_agent.boundary import AgentBoundaryEnforcer

        engine = AgentBoundaryEnforcer()
        result = engine.run(None)
        assert result["agent_identifier"] == ""
        assert result["boundary_domain"] == ""
        assert result["boundary_rules"] == []
        assert result["intrusion_detected"] is False
        assert result["boundary_violation_count"] == 0
        assert result["boundary_enforcement_level"] == 0.0
        assert result["cross_boundary_requests"] == 0
        assert result["boundary_hash"] == ""

    def test_run_with_data(self) -> None:
        from governance.constitutional.multi_agent.boundary import AgentBoundaryEnforcer

        engine = AgentBoundaryEnforcer()
        result = engine.run({
            "agent_identifier": "Agent-Boundary",
            "boundary_domain": "compute_resources",
            "boundary_rules": ["no_access_without_auth"],
            "boundary_violation_count": 2,
            "boundary_enforcement_level": 0.3,
            "cross_boundary_requests": 7,
        })
        assert result["agent_identifier"] == "Agent-Boundary"
        assert result["boundary_domain"] == "compute_resources"
        assert result["boundary_rules"] == ["no_access_without_auth"]
        assert result["intrusion_detected"] is True  # violations + low enforcement
        assert result["boundary_enforcement_level"] == 0.3
        assert len(result["boundary_hash"]) == 64

    def test_clamping_scores(self) -> None:
        from governance.constitutional.multi_agent.boundary import AgentBoundaryEnforcer

        engine = AgentBoundaryEnforcer()
        result = engine.run({"boundary_enforcement_level": -0.5})
        assert result["boundary_enforcement_level"] == 0.0

    def test_to_schema(self) -> None:
        from governance.constitutional.multi_agent.boundary import AgentBoundaryEnforcer
        from governance.constitutional.multi_agent.schemas import AgentBoundary

        engine = AgentBoundaryEnforcer()
        result = engine.run({"agent_identifier": "ID1", "boundary_domain": "domain"})
        schema = engine.to_schema(result)
        assert isinstance(schema, AgentBoundary)
        assert schema.agent_identifier == "ID1"


# ==============================================================================
# Decision Trace Recorder (4)
# ==============================================================================


class TestDecisionTraceRecorder:
    def test_run_none_returns_defaults(self) -> None:
        from governance.constitutional.multi_agent.decision_trace import CollectiveDecisionTraceRecorder

        engine = CollectiveDecisionTraceRecorder()
        result = engine.run(None)
        assert result["decision_topic"] == ""
        assert result["voting_agents"] == []
        assert result["votes_for"] == 0
        assert result["votes_against"] == 0
        assert result["abstentions"] == 0
        assert result["decision_rationale"] == ""
        assert result["decision_timestamp"] == ""
        assert result["trace_hash"] == ""

    def test_run_with_data(self) -> None:
        from governance.constitutional.multi_agent.decision_trace import CollectiveDecisionTraceRecorder

        engine = CollectiveDecisionTraceRecorder()
        result = engine.run({
            "decision_topic": "Resource Allocation",
            "voting_agents": ["A1", "A2", "A3", "A4"],
            "votes_for": 3,
            "votes_against": 1,
            "abstentions": 0,
            "decision_rationale": "Majority rule with quorum",
            "decision_timestamp": "2026-05-27T08:30:00Z",
        })
        assert result["decision_topic"] == "Resource Allocation"
        assert result["voting_agents"] == ["A1", "A2", "A3", "A4"]
        assert result["votes_for"] == 3
        assert result["votes_against"] == 1
        assert result["abstentions"] == 0
        assert len(result["trace_hash"]) == 64

    def test_deterministic_hash(self) -> None:
        from governance.constitutional.multi_agent.decision_trace import CollectiveDecisionTraceRecorder

        engine = CollectiveDecisionTraceRecorder()
        data = {
            "decision_topic": "Test",
            "voting_agents": ["A"],
            "votes_for": 2,
            "votes_against": 0,
            "abstentions": 1,
            "decision_rationale": "reason",
            "decision_timestamp": "now",
        }
        r1 = engine.run(data)
        r2 = engine.run(data)
        assert r1["trace_hash"] == r2["trace_hash"]

    def test_to_schema(self) -> None:
        from governance.constitutional.multi_agent.decision_trace import CollectiveDecisionTraceRecorder
        from governance.constitutional.multi_agent.schemas import CollectiveDecisionTrace

        engine = CollectiveDecisionTraceRecorder()
        result = engine.run({"decision_topic": "Topic", "votes_for": 5})
        schema = engine.to_schema(result)
        assert isinstance(schema, CollectiveDecisionTrace)
        assert schema.decision_topic == "Topic"


# ==============================================================================
# Engine singleton + assess (5)
# ==============================================================================


class TestMultiAgentGovernanceEngineSingleton:
    def test_singleton_returns_same_instance(self) -> None:
        from governance.constitutional.multi_agent.engine import MultiAgentGovernanceEngine

        e1 = MultiAgentGovernanceEngine()
        e2 = MultiAgentGovernanceEngine()
        assert e1 is e2

    def test_get_instance(self) -> None:
        from governance.constitutional.multi_agent.engine import MultiAgentGovernanceEngine

        e = MultiAgentGovernanceEngine.get_instance()
        assert isinstance(e, MultiAgentGovernanceEngine)

    def test_reset_instance(self) -> None:
        from governance.constitutional.multi_agent.engine import MultiAgentGovernanceEngine

        MultiAgentGovernanceEngine.reset_instance()
        e1 = MultiAgentGovernanceEngine()
        MultiAgentGovernanceEngine.reset_instance()
        e2 = MultiAgentGovernanceEngine()
        # After reset, new instances should be different
        assert e1 is not e2

    def test_get_engine_helper(self) -> None:
        from governance.constitutional.multi_agent.engine import get_engine

        e = get_engine()
        from governance.constitutional.multi_agent.engine import MultiAgentGovernanceEngine
        assert isinstance(e, MultiAgentGovernanceEngine)


class TestMultiAgentGovernanceEngineAssess:
    def test_assess_produces_complete_report(self) -> None:
        from governance.constitutional.multi_agent.engine import MultiAgentGovernanceEngine

        MultiAgentGovernanceEngine.reset_instance()
        engine = MultiAgentGovernanceEngine()
        data = {
            "coordination": {
                "participating_agents": ["Agent1", "Agent2", "Agent3"],
                "coordination_protocol": "consensus",
                "consensus_threshold": 0.66,
                "current_consensus_level": 0.8,
                "voting_round": 2,
                "coordination_effectiveness": 0.85,
            },
            "negotiation": {
                "initiating_agent": "Agent1",
                "target_agent": "Agent2",
                "proposal_summary": "Share compute",
                "counter_proposals": ["Proposal A"],
                "negotiation_rounds": 2,
                "compromise_score": 0.9,
            },
            "arbitration": {
                "conflicting_agents": ["Agent1", "Agent3"],
                "conflict_type": "resource",
                "arbitration_rule_applied": "fair_share",
                "arbitration_confidence": 0.88,
                "precedent_cited": ["Case01"],
            },
            "inheritance_network": {
                "root_constitution_id": "CONST-MAIN",
                "inherited_constitutions": ["CONST-1", "CONST-2"],
                "inheritance_depth": 2,
                "network_coherence": 0.72,
            },
            "consistency": {
                "governance_domains": ["privacy", "security", "ethics"],
                "consistency_score": 0.91,
                "verification_method": "zk-STARK",
                "audit_trail_complete": True,
            },
            "boundary": {
                "agent_identifier": "Boundary-Agent",
                "boundary_domain": "decision_making",
                "boundary_enforcement_level": 0.75,
                "cross_boundary_requests": 3,
            },
            "decision_trace": {
                "decision_topic": "Budget Q3",
                "voting_agents": ["A", "B", "C"],
                "votes_for": 2,
                "votes_against": 1,
                "abstentions": 0,
                "decision_rationale": "Majority vote",
            },
        }
        report = engine.assess(data)

        assert report.report_id.startswith("CMA-")
        assert isinstance(report.generated_at, datetime)
        assert report.coordination is not None
        assert report.negotiation is not None
        assert report.arbitration is not None
        assert report.inheritance_network is not None
        assert report.consistency is not None
        assert report.boundary is not None
        assert report.decision_trace is not None
        assert report.overall_multi_agent_score > 0
        assert len(report.summary) > 0

    def test_report_id_format(self) -> None:
        from governance.constitutional.multi_agent.engine import MultiAgentGovernanceEngine

        MultiAgentGovernanceEngine.reset_instance()
        engine = MultiAgentGovernanceEngine()
        report = engine.assess({})
        assert report.report_id.startswith("CMA-")
        # Format: CMA-YYYYMMDD-HHMMSS-xxxxxxxx
        parts = report.report_id.split("-")
        assert len(parts) == 4
        assert parts[0] == "CMA"
        assert len(parts[1]) == 8  # YYYYMMDD
        assert len(parts[2]) == 6  # HHMMSS
        assert len(parts[3]) == 8  # hex

    def test_assess_with_empty_data(self) -> None:
        from governance.constitutional.multi_agent.engine import MultiAgentGovernanceEngine

        MultiAgentGovernanceEngine.reset_instance()
        engine = MultiAgentGovernanceEngine()
        report = engine.assess({})
        assert report.report_id.startswith("CMA-")
        assert report.overall_multi_agent_score == 0.0
        assert report.coordination is not None
        assert report.negotiation is not None

    def test_assess_with_partial_data(self) -> None:
        from governance.constitutional.multi_agent.engine import MultiAgentGovernanceEngine

        MultiAgentGovernanceEngine.reset_instance()
        engine = MultiAgentGovernanceEngine()
        data = {
            "coordination": {
                "coordination_effectiveness": 0.5,
            },
            "boundary": {
                "boundary_enforcement_level": 0.4,
            },
        }
        report = engine.assess(data)
        assert report.coordination is not None
        assert report.coordination.coordination_effectiveness == 0.5
        assert report.boundary is not None
        assert report.boundary.boundary_enforcement_level == 0.4
        assert report.negotiation is not None  # defaults from run(None)


# ==============================================================================
# Reporter (5)
# ==============================================================================


class TestMultiAgentGovernanceReporter:
    @staticmethod
    def _make_sample_report():
        from governance.constitutional.multi_agent import schemas

        coordination = schemas.MultiAgentConstitutionalCoordination(
            coordination_id="CMA-CO-test",
            participating_agents=["A1", "A2"],
            coordination_protocol="consensus",
            consensus_threshold=0.66,
            current_consensus_level=0.8,
            voting_round=3,
            deadlock_detected=False,
            coordination_effectiveness=0.85,
            coordination_hash="a" * 64,
        )
        negotiation = schemas.AgentNegotiationProtocol(
            negotiation_id="CMA-NG-test",
            initiating_agent="Agent1",
            target_agent="Agent2",
            proposal_summary="Share GPU",
            counter_proposals=["Alternative A"],
            accepted=True,
            negotiation_rounds=2,
            compromise_score=0.9,
            negotiation_hash="b" * 64,
        )
        arbitration = schemas.ConflictArbitrationRecord(
            arbitration_id="CMA-AR-test",
            conflicting_agents=["AgentX", "AgentY"],
            conflict_type="resource",
            arbitration_rule_applied="round_robin",
            resolution_accepted=True,
            appeal_count=0,
            arbitration_confidence=0.92,
            precedent_cited=["Case-01"],
            arbitration_hash="c" * 64,
        )
        inheritance = schemas.ConstitutionalInheritanceNetwork(
            network_id="CMA-CI-test",
            root_constitution_id="CONST-root",
            inherited_constitutions=["CONST-1"],
            inheritance_depth=1,
            amendment_propagation_status="propagated",
            fork_count=0,
            merge_count=0,
            network_coherence=0.88,
            network_hash="d" * 64,
        )
        consistency_schema = schemas.VerifiableGovernanceConsistency(
            consistency_id="CMA-VC-test",
            governance_domains=["privacy", "security"],
            consistency_score=0.95,
            violation_count=0,
            cross_referenced_articles=["Art.1", "Art.2"],
            verification_method="zk-STARK",
            audit_trail_complete=True,
            zk_proof_hash="e" * 64,
            consistency_hash="f" * 64,
        )
        boundary = schemas.AgentBoundary(
            boundary_id="CMA-SB-test",
            agent_identifier="BoundaryAgent",
            boundary_domain="data_realm",
            boundary_rules=["no_unauthorized_access"],
            intrusion_detected=False,
            boundary_violation_count=0,
            boundary_enforcement_level=0.9,
            cross_boundary_requests=1,
            boundary_hash="g" * 64,
        )
        decision = schemas.CollectiveDecisionTrace(
            trace_id="CMA-CD-test",
            decision_topic="Budget Q3 2026",
            voting_agents=["Agent1", "Agent2", "Agent3"],
            votes_for=2,
            votes_against=1,
            abstentions=0,
            decision_rationale="Majority vote, budget approved",
            decision_timestamp="2026-05-27T10:00:00Z",
            trace_hash="h" * 64,
        )
        return schemas.MultiAgentGovernanceReport(
            report_id="CMA-20260527-120000-abc12345",
            coordination=coordination,
            negotiation=negotiation,
            arbitration=arbitration,
            inheritance_network=inheritance,
            consistency=consistency_schema,
            boundary=boundary,
            decision_trace=decision,
            overall_multi_agent_score=0.85,
            summary="All multi-agent governance checks passed.",
            generated_at=datetime(2026, 5, 27, 12, 0, 0),
        )

    def test_export_json_contains_keys(self) -> None:
        from governance.constitutional.multi_agent.reporter import MultiAgentGovernanceReporter

        reporter = MultiAgentGovernanceReporter(output_dir="/tmp")
        report = self._make_sample_report()
        json_str = reporter.export_json(report)
        parsed = json.loads(json_str)
        assert parsed["report_id"] == report.report_id
        assert "coordination" in parsed
        assert "negotiation" in parsed
        assert "arbitration" in parsed
        assert "inheritance_network" in parsed
        assert "consistency" in parsed
        assert "boundary" in parsed
        assert "decision_trace" in parsed

    def test_export_markdown_has_sections(self) -> None:
        from governance.constitutional.multi_agent.reporter import MultiAgentGovernanceReporter

        reporter = MultiAgentGovernanceReporter(output_dir="/tmp")
        report = self._make_sample_report()
        md = reporter.export_markdown(report)
        assert "# Multi-Agent Governance Report" in md
        assert "## Summary" in md
        assert "## Multi-Agent Coordination" in md
        assert "## Agent Negotiation" in md
        assert "## Conflict Arbitration" in md
        assert "## Constitutional Inheritance Network" in md
        assert "## Governance Consistency" in md
        assert "## Agent Boundary" in md
        assert "## Collective Decision Trace" in md

    def test_export_html_wraps_content(self) -> None:
        from governance.constitutional.multi_agent.reporter import MultiAgentGovernanceReporter

        reporter = MultiAgentGovernanceReporter(output_dir="/tmp")
        report = self._make_sample_report()
        html = reporter.export_html(report)
        assert "<html>" in html
        assert "Multi-Agent Governance Report" in html
        assert "</html>" in html

    def test_export_grafana_has_panels(self) -> None:
        from governance.constitutional.multi_agent.reporter import MultiAgentGovernanceReporter

        reporter = MultiAgentGovernanceReporter(output_dir="/tmp")
        report = self._make_sample_report()
        grafana = reporter.export_grafana(report)
        parsed = json.loads(grafana)
        assert "dashboard" in parsed
        assert parsed["dashboard"]["title"].startswith("Multi-Agent Governance")
        assert len(parsed["dashboard"]["panels"]) >= 4

    def test_export_grafana_has_correct_panel_structure(self) -> None:
        from governance.constitutional.multi_agent.reporter import MultiAgentGovernanceReporter

        reporter = MultiAgentGovernanceReporter(output_dir="/tmp")
        report = self._make_sample_report()
        grafana = reporter.export_grafana(report)
        parsed = json.loads(grafana)
        panel = parsed["dashboard"]["panels"][0]
        assert "title" in panel
        assert "type" in panel
        assert "value" in panel
        assert "max" in panel


# ==============================================================================
# Deterministic hash tests across components (3)
# ==============================================================================


class TestDeterministicHashes:
    def test_coordination_hash_deterministic(self) -> None:
        from governance.constitutional.multi_agent.coordination import MultiAgentCoordinationEngine

        engine = MultiAgentCoordinationEngine()
        data = {
            "participating_agents": ["A", "B"],
            "coordination_protocol": "test",
            "consensus_threshold": 0.5,
            "current_consensus_level": 0.6,
            "voting_round": 1,
            "deadlock_detected": False,
            "coordination_effectiveness": 0.7,
        }
        r1 = engine.run(data)
        r2 = engine.run(data)
        assert r1["coordination_hash"] == r2["coordination_hash"]

    def test_arbitration_hash_deterministic(self) -> None:
        from governance.constitutional.multi_agent.arbitration import ConflictArbitrationEngine

        engine = ConflictArbitrationEngine()
        data = {
            "conflicting_agents": ["X", "Y"],
            "conflict_type": "test",
            "arbitration_rule_applied": "rule1",
            "resolution_accepted": True,
            "appeal_count": 0,
            "arbitration_confidence": 0.8,
            "precedent_cited": ["P1"],
        }
        r1 = engine.run(data)
        r2 = engine.run(data)
        assert r1["arbitration_hash"] == r2["arbitration_hash"]

    def test_consistency_hash_deterministic(self) -> None:
        from governance.constitutional.multi_agent.consistency import GovernanceConsistencyVerifier

        engine = GovernanceConsistencyVerifier()
        data = {
            "governance_domains": ["domain1", "domain2"],
            "consistency_score": 0.9,
            "violation_count": 0,
            "cross_referenced_articles": ["A1"],
            "verification_method": "zk",
            "audit_trail_complete": True,
            "zk_proof_hash": "",
        }
        r1 = engine.run(data)
        r2 = engine.run(data)
        assert r1["consistency_hash"] == r2["consistency_hash"]
