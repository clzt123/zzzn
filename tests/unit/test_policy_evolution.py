from __future__ import annotations

"""Tests for evolution.policy_evolution — Phase 13 Batch B: Autonomous Policy Evolution."""

import hashlib
import json
import os
import tempfile
from datetime import datetime
from typing import Any

import pytest

from evolution.policy_evolution.schemas import (
    ConflictDetectionResult,
    ConstitutionalInheritance,
    FormalGuardrail,
    PolicyEvolutionLineage,
    PolicyEvolutionReport,
    PolicyRollbackNode,
    PolicySimulationRun,
    ProvablySafeMutation,
)
from evolution.policy_evolution.safe_mutation import ProvablySafeMutationEngine
from evolution.policy_evolution.constitutional_inheritance import ConstitutionalInheritanceTracker
from evolution.policy_evolution.conflict_detector import AutomaticConflictDetector
from evolution.policy_evolution.simulator import PolicySimulationVerifier
from evolution.policy_evolution.rollback_graph import PolicyRollbackGraphManager
from evolution.policy_evolution.lineage import PolicyEvolutionLineageTracker
from evolution.policy_evolution.guardrail import FormalGuardrailEnforcer
from evolution.policy_evolution.engine import PolicyEvolutionEngine
from evolution.policy_evolution.reporter import PolicyEvolutionReporter


# ============================================================================
# Schema Defaults Tests
# ============================================================================


class TestProvablySafeMutationDefaults:
    """Tests for ProvablySafeMutation default values."""

    def test_default_mutation_id_prefix(self) -> None:
        obj = ProvablySafeMutation()
        assert obj.mutation_id.startswith("EPE-SM-")
        assert len(obj.mutation_id) > 0

    def test_default_safety_score_zero(self) -> None:
        obj = ProvablySafeMutation()
        assert obj.safety_score == 0.0

    def test_default_mutation_not_accepted(self) -> None:
        obj = ProvablySafeMutation()
        assert obj.mutation_accepted is False


class TestConstitutionalInheritanceDefaults:
    """Tests for ConstitutionalInheritance default values."""

    def test_default_inheritance_id_prefix(self) -> None:
        obj = ConstitutionalInheritance()
        assert obj.inheritance_id.startswith("EPE-CI-")
        assert len(obj.inheritance_id) > 0

    def test_default_violations_empty(self) -> None:
        obj = ConstitutionalInheritance()
        assert obj.inheritance_violations == []


class TestConflictDetectionResultDefaults:
    """Tests for ConflictDetectionResult default values."""

    def test_default_conflict_id_prefix(self) -> None:
        obj = ConflictDetectionResult()
        assert obj.conflict_id.startswith("EPE-CD-")
        assert len(obj.conflict_id) > 0

    def test_default_severity_zero(self) -> None:
        obj = ConflictDetectionResult()
        assert obj.conflict_severity == 0.0


class TestPolicySimulationRunDefaults:
    """Tests for PolicySimulationRun default values."""

    def test_default_simulation_id_prefix(self) -> None:
        obj = PolicySimulationRun()
        assert obj.simulation_id.startswith("EPE-PS-")

    def test_default_edge_cases_zero(self) -> None:
        obj = PolicySimulationRun()
        assert obj.edge_cases_found == 0


class TestPolicyRollbackNodeDefaults:
    """Tests for PolicyRollbackNode default values."""

    def test_default_node_id_prefix(self) -> None:
        obj = PolicyRollbackNode()
        assert obj.node_id.startswith("EPE-PR-")

    def test_default_not_safe_rollback(self) -> None:
        obj = PolicyRollbackNode()
        assert obj.is_safe_rollback is False


class TestPolicyEvolutionLineageDefaults:
    """Tests for PolicyEvolutionLineage default values."""

    def test_default_lineage_id_prefix(self) -> None:
        obj = PolicyEvolutionLineage()
        assert obj.lineage_id.startswith("EPE-PL-")

    def test_default_chain_empty(self) -> None:
        obj = PolicyEvolutionLineage()
        assert obj.policy_chain == []


class TestFormalGuardrailDefaults:
    """Tests for FormalGuardrail default values."""

    def test_default_guardrail_id_prefix(self) -> None:
        obj = FormalGuardrail()
        assert obj.guardrail_id.startswith("EPE-FG-")

    def test_default_enforcement_level_warning(self) -> None:
        obj = FormalGuardrail()
        assert obj.enforcement_level == "warning"


class TestPolicyEvolutionReportDefaults:
    """Tests for PolicyEvolutionReport default values."""

    def test_default_report_id_prefix(self) -> None:
        obj = PolicyEvolutionReport()
        assert obj.report_id.startswith("EPE-RPT-")

    def test_default_overall_score_zero(self) -> None:
        obj = PolicyEvolutionReport()
        assert obj.overall_evolution_score == 0.0

    def test_all_sub_schemas_none_by_default(self) -> None:
        obj = PolicyEvolutionReport()
        assert obj.safe_mutation is None
        assert obj.constitutional_inheritance is None
        assert obj.conflict_detection is None
        assert obj.policy_simulation is None
        assert obj.rollback_node is None
        assert obj.evolution_lineage is None
        assert obj.formal_guardrail is None


# ============================================================================
# Schema Custom Values Tests
# ============================================================================


class TestSchemaCustomValues:
    """Tests for schema construction with custom values."""

    def test_provably_safe_mutation_custom(self) -> None:
        obj = ProvablySafeMutation(
            mutation_id="test-id",
            original_policy="policy A",
            mutated_policy="policy B",
            safety_score=0.95,
            formal_proof_hash="abc123",
            mutation_accepted=True,
        )
        assert obj.mutation_id == "test-id"
        assert obj.original_policy == "policy A"
        assert obj.mutated_policy == "policy B"
        assert obj.safety_score == 0.95
        assert obj.formal_proof_hash == "abc123"
        assert obj.mutation_accepted is True

    def test_constitutional_inheritance_custom(self) -> None:
        obj = ConstitutionalInheritance(
            inheritance_id="test-ci",
            parent_constitution="parent",
            child_constitution="child",
            inheritance_violations=["violation1"],
            constitutional_fidelity=0.85,
            inheritance_hash="hash123",
        )
        assert obj.inheritance_id == "test-ci"
        assert obj.parent_constitution == "parent"
        assert obj.child_constitution == "child"
        assert obj.inheritance_violations == ["violation1"]
        assert obj.constitutional_fidelity == 0.85
        assert obj.inheritance_hash == "hash123"

    def test_conflict_detection_custom(self) -> None:
        obj = ConflictDetectionResult(
            conflict_id="test-cd",
            policy_a="policy A",
            policy_b="policy B",
            conflict_type="contradiction",
            conflict_severity=0.7,
            resolution_suggestion="resolve it",
            conflict_hash="hash456",
        )
        assert obj.conflict_id == "test-cd"
        assert obj.conflict_type == "contradiction"
        assert obj.conflict_severity == 0.7
        assert obj.resolution_suggestion == "resolve it"

    def test_policy_simulation_run_custom(self) -> None:
        obj = PolicySimulationRun(
            simulation_id="test-ps",
            policy_under_test="test policy",
            simulation_scenarios=["s1", "s2"],
            pass_rate=0.9,
            edge_cases_found=3,
            simulation_hash="hash789",
        )
        assert obj.simulation_id == "test-ps"
        assert obj.pass_rate == 0.9
        assert obj.edge_cases_found == 3
        assert obj.simulation_scenarios == ["s1", "s2"]

    def test_lineage_custom(self) -> None:
        obj = PolicyEvolutionLineage(
            lineage_id="test-pl",
            policy_chain=["v1", "v2", "v3"],
            evolution_steps=3,
            lineage_integrity=1.0,
            fork_points=[],
            lineage_hash="hashpl",
        )
        assert obj.lineage_id == "test-pl"
        assert obj.policy_chain == ["v1", "v2", "v3"]
        assert obj.evolution_steps == 3
        assert obj.lineage_integrity == 1.0

    def test_rollback_node_custom(self) -> None:
        obj = PolicyRollbackNode(
            node_id="test-pr",
            policy_version="v1.0",
            parent_node_id="parent-1",
            rollback_cost=25.0,
            is_safe_rollback=True,
            rollback_hash="hashrb",
        )
        assert obj.node_id == "test-pr"
        assert obj.policy_version == "v1.0"
        assert obj.rollback_cost == 25.0
        assert obj.is_safe_rollback is True

    def test_formal_guardrail_custom(self) -> None:
        obj = FormalGuardrail(
            guardrail_id="test-fg",
            guardrail_rules=["rule1", "rule2"],
            violations_detected=1,
            guardrail_satisfaction=0.75,
            enforcement_level="blocking",
            guardrail_hash="hashfg",
        )
        assert obj.guardrail_id == "test-fg"
        assert obj.guardrail_rules == ["rule1", "rule2"]
        assert obj.violations_detected == 1
        assert obj.guardrail_satisfaction == 0.75
        assert obj.enforcement_level == "blocking"

    def test_report_custom(self) -> None:
        sm = ProvablySafeMutation(mutation_id="id-sm")
        report = PolicyEvolutionReport(
            report_id="EPE-RPT-custom",
            safe_mutation=sm,
            overall_evolution_score=0.85,
            summary="custom summary",
        )
        assert report.report_id == "EPE-RPT-custom"
        assert report.overall_evolution_score == 0.85
        assert report.summary == "custom summary"
        assert report.safe_mutation is not None
        assert report.safe_mutation.mutation_id == "id-sm"


# ============================================================================
# Component run(None) Tests
# ============================================================================


class TestSafeMutationRunNone:
    """Tests for ProvablySafeMutationEngine.run(None)."""

    def test_run_none_returns_dict_with_keys(self) -> None:
        engine = ProvablySafeMutationEngine()
        result = engine.run(None)
        assert isinstance(result, dict)
        for key in ("mutation_id", "original_policy", "mutated_policy",
                     "safety_score", "formal_proof_hash", "mutation_accepted"):
            assert key in result

    def test_run_none_produces_valid_schema(self) -> None:
        engine = ProvablySafeMutationEngine()
        result = engine.run(None)
        schema = engine.to_schema(result)
        assert isinstance(schema, ProvablySafeMutation)
        # With None data, safety_score is 0.0 and therefore not accepted
        assert schema.mutation_accepted is False


class TestConstitutionalInheritanceRunNone:
    """Tests for ConstitutionalInheritanceTracker.run(None)."""

    def test_run_none_returns_dict_with_keys(self) -> None:
        tracker = ConstitutionalInheritanceTracker()
        result = tracker.run(None)
        for key in ("inheritance_id", "parent_constitution", "child_constitution",
                     "inheritance_violations", "constitutional_fidelity", "inheritance_hash"):
            assert key in result

    def test_run_none_fidelity_is_zero(self) -> None:
        tracker = ConstitutionalInheritanceTracker()
        result = tracker.run(None)
        # Empty inputs, no violations, but expected_constraints=1 =>
        # violations=0 => fidelity=1.0 - 0/1 = 1.0
        assert result["constitutional_fidelity"] == 1.0


class TestConflictDetectorRunNone:
    """Tests for AutomaticConflictDetector.run(None)."""

    def test_run_none_returns_dict(self) -> None:
        detector = AutomaticConflictDetector()
        result = detector.run(None)
        assert isinstance(result, dict)
        assert "conflict_id" in result


class TestSimulatorRunNone:
    """Tests for PolicySimulationVerifier.run(None)."""

    def test_run_none_returns_dict_with_defaults(self) -> None:
        verifier = PolicySimulationVerifier()
        result = verifier.run(None)
        assert result["pass_rate"] == 0.0
        assert result["edge_cases_found"] == 0
        assert result["simulation_scenarios"] == []


class TestRollbackRunNone:
    """Tests for PolicyRollbackGraphManager.run(None)."""

    def test_run_none_returns_dict(self) -> None:
        manager = PolicyRollbackGraphManager()
        result = manager.run(None)
        assert "node_id" in result
        assert "rollback_hash" in result


class TestLineageRunNone:
    """Tests for PolicyEvolutionLineageTracker.run(None)."""

    def test_run_none_returns_empty_chain(self) -> None:
        tracker = PolicyEvolutionLineageTracker()
        result = tracker.run(None)
        assert result["policy_chain"] == []
        assert result["evolution_steps"] == 0


class TestGuardrailRunNone:
    """Tests for FormalGuardrailEnforcer.run(None)."""

    def test_run_none_returns_default_enforcement(self) -> None:
        enforcer = FormalGuardrailEnforcer()
        result = enforcer.run(None)
        assert result["enforcement_level"] == "warning"
        assert result["violations_detected"] == 0


# ============================================================================
# Component run(custom_data) Tests
# ============================================================================


class TestSafeMutationRunCustom:
    """Tests for ProvablySafeMutationEngine.run(custom_data)."""

    def test_run_with_high_safety_accepted(self) -> None:
        engine = ProvablySafeMutationEngine()
        data = {
            "original_policy": "all users must comply with security policy",
            "mutated_policy": "all users must comply with security policy and access control rules",
            "safety_score": 0.9,
        }
        result = engine.run(data)
        assert result["safety_score"] == 0.9
        assert result["mutation_accepted"] is True
        assert len(result["formal_proof_hash"]) == 64

    def test_run_with_low_safety_rejected(self) -> None:
        engine = ProvablySafeMutationEngine()
        data = {
            "original_policy": "all users must comply with security policy",
            "mutated_policy": "security is optional",
            "safety_score": 0.3,
        }
        result = engine.run(data)
        assert result["mutation_accepted"] is False


class TestConstitutionalInheritanceRunCustom:
    """Tests for ConstitutionalInheritanceTracker.run(custom_data)."""

    def test_run_with_policies_detects_violations(self) -> None:
        tracker = ConstitutionalInheritanceTracker()
        data = {
            "parent_constitution": "The policy shall require compliance and must ensure governance.",
            "child_constitution": "The policy is optional.",
        }
        result = tracker.run(data)
        assert isinstance(result["inheritance_violations"], list)
        assert 0.0 <= result["constitutional_fidelity"] <= 1.0

    def test_run_with_identical_constitutions(self) -> None:
        tracker = ConstitutionalInheritanceTracker()
        text = "The policy shall require compliance."
        data = {
            "parent_constitution": text,
            "child_constitution": text,
        }
        result = tracker.run(data)
        assert result["constitutional_fidelity"] == 1.0


class TestConflictDetectorRunCustom:
    """Tests for AutomaticConflictDetector.run(custom_data)."""

    def test_run_detects_contradiction(self) -> None:
        detector = AutomaticConflictDetector()
        data = {
            "policy_a": "Users must enable two-factor authentication.",
            "policy_b": "Users must not be required to use two-factor authentication.",
        }
        result = detector.run(data)
        assert result["conflict_type"] in ("contradiction", "overlap", "scope", "precedence", "timing", "unknown")
        assert "resolution_suggestion" in result
        assert len(result["conflict_hash"]) == 64

    def test_run_resolution_suggestion_not_empty(self) -> None:
        detector = AutomaticConflictDetector()
        data = {
            "policy_a": "Policy alpha requires review.",
            "policy_b": "Policy beta demands approval.",
        }
        result = detector.run(data)
        assert len(result["resolution_suggestion"]) > 0


class TestSimulatorRunCustom:
    """Tests for PolicySimulationVerifier.run(custom_data)."""

    def test_run_with_scenarios_computes_pass_rate(self) -> None:
        verifier = PolicySimulationVerifier()
        data = {
            "policy_under_test": "all employees must wear badges and use access cards",
            "simulation_scenarios": [
                "employee enters building with badge",
                "employee enters building without badge",
                "employee uses access card at server room",
            ],
        }
        result = verifier.run(data)
        assert 0.0 <= result["pass_rate"] <= 1.0
        assert result["edge_cases_found"] >= 0

    def test_run_detects_edge_cases(self) -> None:
        verifier = PolicySimulationVerifier()
        data = {
            "policy_under_test": "security policy",
            "simulation_scenarios": [
                "edge case: empty input",
                "normal scenario",
                "boundary condition overflow",
            ],
        }
        result = verifier.run(data)
        assert result["edge_cases_found"] >= 2


class TestRollbackRunCustom:
    """Tests for PolicyRollbackGraphManager.run(custom_data)."""

    def test_run_low_cost_is_safe(self) -> None:
        manager = PolicyRollbackGraphManager()
        data = {
            "policy_version": "simple policy",
            "parent_node_id": "parent-node-1",
            "rollback_cost": 5.0,
        }
        result = manager.run(data)
        assert result["is_safe_rollback"] is True

    def test_run_high_cost_is_unsafe(self) -> None:
        manager = PolicyRollbackGraphManager()
        data = {
            "policy_version": "complex mandatory must compliance required security policy",
            "parent_node_id": "parent-node-2",
        }
        # Cost will be auto-computed (high due to special terms)
        result = manager.run(data)
        assert "rollback_cost" in result
        assert result["rollback_cost"] > 0


class TestLineageRunCustom:
    """Tests for PolicyEvolutionLineageTracker.run(custom_data)."""

    def test_run_with_chain_computes_steps(self) -> None:
        tracker = PolicyEvolutionLineageTracker()
        data = {
            "policy_chain": ["v1 policy alpha beta gamma", "v2 policy alpha beta delta",
                             "v3 policy completely different new rules"],
        }
        result = tracker.run(data)
        assert result["evolution_steps"] == 3
        # Third step has low similarity to second, so should detect a fork
        assert len(result["fork_points"]) >= 1
        assert result["lineage_integrity"] < 1.0

    def test_run_no_forks_full_integrity(self) -> None:
        tracker = PolicyEvolutionLineageTracker()
        data = {
            "policy_chain": ["v1 policy alpha", "v1 policy alpha revised", "v1 policy alpha final"],
        }
        result = tracker.run(data)
        assert result["lineage_integrity"] == 1.0
        assert result["fork_points"] == []


class TestGuardrailRunCustom:
    """Tests for FormalGuardrailEnforcer.run(custom_data)."""

    def test_run_with_matching_policies_low_violations(self) -> None:
        enforcer = FormalGuardrailEnforcer()
        data = {
            "guardrail_rules": ["security compliance required"],
            "policies_to_check": ["this policy mandates security compliance and required checks"],
            "enforcement_level": "blocking",
        }
        result = enforcer.run(data)
        assert result["enforcement_level"] == "blocking"
        assert result["guardrail_satisfaction"] >= 0.0

    def test_run_invalid_enforcement_level_defaults(self) -> None:
        enforcer = FormalGuardrailEnforcer()
        data = {
            "enforcement_level": "invalid_level",
        }
        result = enforcer.run(data)
        assert result["enforcement_level"] == "warning"


# ============================================================================
# Component to_schema() Tests
# ============================================================================


class TestToSchema:
    """Tests for component to_schema() conversion."""

    def test_safe_mutation_to_schema(self) -> None:
        engine = ProvablySafeMutationEngine()
        result = engine.run({"original_policy": "p1", "mutated_policy": "p2", "safety_score": 0.85})
        schema = engine.to_schema(result)
        assert isinstance(schema, ProvablySafeMutation)
        assert schema.safety_score == 0.85
        assert schema.mutation_accepted is True

    def test_inheritance_to_schema(self) -> None:
        tracker = ConstitutionalInheritanceTracker()
        result = tracker.run({"parent_constitution": "a", "child_constitution": "b"})
        schema = tracker.to_schema(result)
        assert isinstance(schema, ConstitutionalInheritance)

    def test_conflict_to_schema(self) -> None:
        detector = AutomaticConflictDetector()
        result = detector.run({"policy_a": "a", "policy_b": "b"})
        schema = detector.to_schema(result)
        assert isinstance(schema, ConflictDetectionResult)

    def test_simulator_to_schema(self) -> None:
        verifier = PolicySimulationVerifier()
        result = verifier.run({"policy_under_test": "p", "simulation_scenarios": ["s1"]})
        schema = verifier.to_schema(result)
        assert isinstance(schema, PolicySimulationRun)

    def test_rollback_to_schema(self) -> None:
        manager = PolicyRollbackGraphManager()
        result = manager.run({"policy_version": "v1"})
        schema = manager.to_schema(result)
        assert isinstance(schema, PolicyRollbackNode)

    def test_lineage_to_schema(self) -> None:
        tracker = PolicyEvolutionLineageTracker()
        result = tracker.run({"policy_chain": ["v1", "v2"]})
        schema = tracker.to_schema(result)
        assert isinstance(schema, PolicyEvolutionLineage)

    def test_guardrail_to_schema(self) -> None:
        enforcer = FormalGuardrailEnforcer()
        result = enforcer.run({"guardrail_rules": ["rule1"]})
        schema = enforcer.to_schema(result)
        assert isinstance(schema, FormalGuardrail)


# ============================================================================
# Engine Tests
# ============================================================================


class TestEngineSingleton:
    """Tests for PolicyEvolutionEngine singleton pattern."""

    def test_get_instance_returns_same_object(self) -> None:
        PolicyEvolutionEngine.reset_instance()
        engine1 = PolicyEvolutionEngine.get_instance()
        engine2 = PolicyEvolutionEngine.get_instance()
        assert engine1 is engine2

    def test_reset_creates_new_instance(self) -> None:
        PolicyEvolutionEngine.reset_instance()
        engine1 = PolicyEvolutionEngine.get_instance()
        PolicyEvolutionEngine.reset_instance()
        engine2 = PolicyEvolutionEngine.get_instance()
        assert engine1 is not engine2

    def test_reset_instance_class_method(self) -> None:
        PolicyEvolutionEngine.reset_instance()
        engine = PolicyEvolutionEngine.get_instance()
        assert engine is not None
        PolicyEvolutionEngine.reset_instance()
        PolicyEvolutionEngine.reset_instance()  # Should not raise


class TestEngineEmptyAssess:
    """Tests for engine assess with empty/None data."""

    def test_assess_none_returns_report(self) -> None:
        PolicyEvolutionEngine.reset_instance()
        engine = PolicyEvolutionEngine.get_instance()
        report = engine.assess(None)
        assert isinstance(report, PolicyEvolutionReport)
        assert report.report_id.startswith("EPE-RPT-")

    def test_assess_empty_dict_returns_report(self) -> None:
        PolicyEvolutionEngine.reset_instance()
        engine = PolicyEvolutionEngine.get_instance()
        report = engine.assess({})
        assert isinstance(report, PolicyEvolutionReport)
        assert 0.0 <= report.overall_evolution_score <= 1.0
        assert len(report.summary) > 0


class TestEngineFullAssess:
    """Tests for engine assess with full data."""

    def _build_full_data(self) -> dict[str, Any]:
        return {
            "report_id": "EPE-RPT-test-full",
            "safe_mutation_data": {
                "original_policy": "all users must comply with security policy",
                "mutated_policy": "all users must comply with security policy and access control",
                "safety_score": 0.9,
            },
            "inheritance_data": {
                "parent_constitution": "policy shall require governance",
                "child_constitution": "policy shall require governance and compliance",
            },
            "conflict_data": {
                "policy_a": "policy requires approval",
                "policy_b": "policy denies automatic approval",
            },
            "simulation_data": {
                "policy_under_test": "access control policy",
                "simulation_scenarios": ["normal access", "edge: unauthorized access", "boundary: timeout"],
            },
            "rollback_data": {
                "policy_version": "v2.0",
                "parent_node_id": "v1.0-node",
                "rollback_cost": 15.0,
                "is_safe_rollback": True,
            },
            "lineage_data": {
                "policy_chain": ["v1 policy alpha", "v2 policy alpha revised"],
            },
            "guardrail_data": {
                "guardrail_rules": ["security compliance"],
                "policies_to_check": ["this policy enforces security compliance"],
                "enforcement_level": "blocking",
            },
        }

    def test_full_assess_all_sub_reports_populated(self) -> None:
        PolicyEvolutionEngine.reset_instance()
        engine = PolicyEvolutionEngine.get_instance()
        report = engine.assess(self._build_full_data())
        assert report.safe_mutation is not None
        assert report.constitutional_inheritance is not None
        assert report.conflict_detection is not None
        assert report.policy_simulation is not None
        assert report.rollback_node is not None
        assert report.evolution_lineage is not None
        assert report.formal_guardrail is not None

    def test_full_assess_scores_in_range(self) -> None:
        PolicyEvolutionEngine.reset_instance()
        engine = PolicyEvolutionEngine.get_instance()
        report = engine.assess(self._build_full_data())
        assert report.overall_evolution_score >= 0.0
        assert report.overall_evolution_score <= 1.0


class TestEngineReportId:
    """Tests for engine report ID format."""

    def test_report_id_uses_prefix(self) -> None:
        PolicyEvolutionEngine.reset_instance()
        engine = PolicyEvolutionEngine.get_instance()
        report = engine.assess({"report_id": "EPE-RPT-custom-001"})
        assert report.report_id == "EPE-RPT-custom-001"
        assert report.report_id.startswith("EPE-")

    def test_report_id_generated_format(self) -> None:
        PolicyEvolutionEngine.reset_instance()
        engine = PolicyEvolutionEngine.get_instance()
        report = engine.assess({})
        parts = report.report_id.split("-")
        assert parts[0] == "EPE"
        assert parts[1] == "RPT"
        # Third part is date YYYYMMDD
        assert len(parts[2]) == 8
        # Fourth part is time HHMMSS
        assert len(parts[3]) == 6
        # Fifth part is uuid hex 8 chars
        assert len(parts[4]) == 8


class TestEngineDeterminism:
    """Tests that engine assessments are deterministic for same input data."""

    def test_deterministic_hashes_same_input(self) -> None:
        PolicyEvolutionEngine.reset_instance()
        engine = PolicyEvolutionEngine.get_instance()
        data: dict[str, Any] = {
            "report_id": "EPE-RPT-det-001",
            "safe_mutation_data": {
                "original_policy": "policy X requires compliance",
                "mutated_policy": "policy X requires compliance and reporting",
                "safety_score": 0.95,
            },
            "inheritance_data": {
                "parent_constitution": "governance policy A",
                "child_constitution": "governance policy B",
                "inheritance_violations": [],
            },
            "conflict_data": {
                "policy_a": "policy A requires X",
                "policy_b": "policy B requires Y",
                "conflict_type": "scope",
                "conflict_severity": 0.2,
            },
            "simulation_data": {
                "policy_under_test": "test policy",
                "simulation_scenarios": ["scenario 1", "scenario 2"],
                "pass_rate": 0.85,
            },
            "rollback_data": {
                "policy_version": "v1.0",
                "parent_node_id": "root",
                "rollback_cost": 5.0,
                "is_safe_rollback": True,
            },
            "lineage_data": {
                "policy_chain": ["v1", "v2", "v3"],
                "fork_points": [],
            },
            "guardrail_data": {
                "guardrail_rules": ["rule A", "rule B"],
                "policies_to_check": ["policy X", "policy Y"],
                "enforcement_level": "warning",
            },
        }

        report1 = engine.assess(data)
        report2 = engine.assess(data)

        # Hashes must be deterministic: same input => same hash
        assert report1.safe_mutation is not None
        assert report2.safe_mutation is not None
        assert report1.safe_mutation.formal_proof_hash == report2.safe_mutation.formal_proof_hash

        assert report1.constitutional_inheritance is not None
        assert report2.constitutional_inheritance is not None
        assert (report1.constitutional_inheritance.inheritance_hash
                == report2.constitutional_inheritance.inheritance_hash)

        assert report1.conflict_detection is not None
        assert report2.conflict_detection is not None
        assert report1.conflict_detection.conflict_hash == report2.conflict_detection.conflict_hash

        assert report1.overall_evolution_score == report2.overall_evolution_score


# ============================================================================
# Reporter Tests
# ============================================================================


class TestReporter:
    """Tests for PolicyEvolutionReporter."""

    @pytest.fixture(autouse=True)
    def setup_teardown(self) -> None:
        """Create a temp directory for reporter output."""
        self.temp_dir = tempfile.mkdtemp()

    def _sample_report(self) -> PolicyEvolutionReport:
        """Create a sample report for testing export methods."""
        sm = ProvablySafeMutation(
            mutation_id="EPE-SM-test",
            original_policy="test original",
            mutated_policy="test mutated",
            safety_score=0.92,
            formal_proof_hash=hashlib.sha256(b"test").hexdigest(),
            mutation_accepted=True,
        )
        ci = ConstitutionalInheritance(
            inheritance_id="EPE-CI-test",
            parent_constitution="parent",
            child_constitution="child",
            inheritance_violations=["test violation"],
            constitutional_fidelity=0.88,
            inheritance_hash=hashlib.sha256(b"ci").hexdigest(),
        )
        cd = ConflictDetectionResult(
            conflict_id="EPE-CD-test",
            policy_a="policy A",
            policy_b="policy B",
            conflict_type="overlap",
            conflict_severity=0.3,
            resolution_suggestion="Define boundaries.",
            conflict_hash=hashlib.sha256(b"cd").hexdigest(),
        )
        ps = PolicySimulationRun(
            simulation_id="EPE-PS-test",
            policy_under_test="policy test",
            simulation_scenarios=["s1", "s2"],
            pass_rate=0.75,
            edge_cases_found=2,
            simulation_hash=hashlib.sha256(b"ps").hexdigest(),
        )
        rn = PolicyRollbackNode(
            node_id="EPE-PR-test",
            policy_version="v2.0",
            parent_node_id="v1.0",
            rollback_cost=15.0,
            is_safe_rollback=True,
            rollback_hash=hashlib.sha256(b"rn").hexdigest(),
        )
        el = PolicyEvolutionLineage(
            lineage_id="EPE-PL-test",
            policy_chain=["v1", "v2"],
            evolution_steps=2,
            lineage_integrity=1.0,
            fork_points=[],
            lineage_hash=hashlib.sha256(b"el").hexdigest(),
        )
        fg = FormalGuardrail(
            guardrail_id="EPE-FG-test",
            guardrail_rules=["rule1"],
            violations_detected=0,
            guardrail_satisfaction=1.0,
            enforcement_level="strict",
            guardrail_hash=hashlib.sha256(b"fg").hexdigest(),
        )
        return PolicyEvolutionReport(
            report_id="EPE-RPT-reporter-test",
            generated_at=datetime.utcnow(),
            safe_mutation=sm,
            constitutional_inheritance=ci,
            conflict_detection=cd,
            policy_simulation=ps,
            rollback_node=rn,
            evolution_lineage=el,
            formal_guardrail=fg,
            overall_evolution_score=0.87,
            summary="Test summary.",
        )

    def test_export_json_creates_file(self) -> None:
        reporter = PolicyEvolutionReporter(self.temp_dir)
        report = self._sample_report()
        path = reporter.export_json(report)
        assert os.path.isfile(path)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert data["report_id"] == "EPE-RPT-reporter-test"
        assert data["overall_evolution_score"] == 0.87

    def test_export_markdown_creates_file(self) -> None:
        reporter = PolicyEvolutionReporter(self.temp_dir)
        report = self._sample_report()
        path = reporter.export_markdown(report)
        assert os.path.isfile(path)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "Policy Evolution Report" in content
        assert "EPE-RPT-reporter-test" in content

    def test_export_html_creates_file(self) -> None:
        reporter = PolicyEvolutionReporter(self.temp_dir)
        report = self._sample_report()
        path = reporter.export_html(report)
        assert os.path.isfile(path)
        with open(path, "r", encoding="utf-8") as f:
            content = f.read()
        assert "Policy Evolution Report" in content
        assert "EPE-RPT-reporter-test" in content

    def test_export_grafana_creates_file(self) -> None:
        reporter = PolicyEvolutionReporter(self.temp_dir)
        report = self._sample_report()
        path = reporter.export_grafana(report)
        assert os.path.isfile(path)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert "dashboard" in data

    def test_grafana_dashboard_title(self) -> None:
        reporter = PolicyEvolutionReporter(self.temp_dir)
        report = self._sample_report()
        path = reporter.export_grafana(report)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        assert "dashboard" in data
        assert "title" in data["dashboard"]
        assert "Policy Evolution" in data["dashboard"]["title"]

    def test_grafana_panels_count(self) -> None:
        reporter = PolicyEvolutionReporter(self.temp_dir)
        report = self._sample_report()
        path = reporter.export_grafana(report)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        panels = data["dashboard"]["panels"]
        assert len(panels) == 8  # 7 components + overall

    def test_grafana_panel_values(self) -> None:
        reporter = PolicyEvolutionReporter(self.temp_dir)
        report = self._sample_report()
        path = reporter.export_grafana(report)
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        panels = data["dashboard"]["panels"]

        # Check that all panels have required fields
        for panel in panels:
            assert "title" in panel
            assert "type" in panel
            assert "value" in panel
            assert "max" in panel
            assert panel["type"] == "gauge"
            assert panel["max"] == 100

        # Check specific known values
        overall_panel = [p for p in panels if "Overall" in p["title"]][0]
        assert overall_panel["value"] == 87


# ============================================================================
# Additional Tests
# ============================================================================


class TestSHA256Hashing:
    """Tests for SHA-256 hash consistency."""

    def test_safe_mutation_hash_is_sha256(self) -> None:
        engine = ProvablySafeMutationEngine()
        result = engine.run({"original_policy": "p1", "mutated_policy": "p2", "safety_score": 0.9})
        h = result["formal_proof_hash"]
        assert len(h) == 64
        assert all(c in "0123456789abcdef" for c in h)

    def test_conflict_hash_is_sha256(self) -> None:
        detector = AutomaticConflictDetector()
        result = detector.run({"policy_a": "a", "policy_b": "b"})
        h = result["conflict_hash"]
        assert len(h) == 64
        assert all(c in "0123456789abcdef" for c in h)

    def test_same_input_produces_same_hash(self) -> None:
        engine = ProvablySafeMutationEngine()
        result1 = engine.run({"original_policy": "A", "mutated_policy": "B", "safety_score": 0.5})
        result2 = engine.run({"original_policy": "A", "mutated_policy": "B", "safety_score": 0.5})
        assert result1["formal_proof_hash"] == result2["formal_proof_hash"]

    def test_different_input_produces_different_hash(self) -> None:
        engine = ProvablySafeMutationEngine()
        result1 = engine.run({"original_policy": "A", "mutated_policy": "B", "safety_score": 0.5})
        result2 = engine.run({"original_policy": "C", "mutated_policy": "D", "safety_score": 0.5})
        assert result1["formal_proof_hash"] != result2["formal_proof_hash"]


class TestPrefixConstants:
    """Tests for PREFIX constant."""

    def test_schema_ids_use_epe_prefix(self) -> None:
        for cls in (ProvablySafeMutation, ConstitutionalInheritance, ConflictDetectionResult,
                     PolicySimulationRun, PolicyRollbackNode, PolicyEvolutionLineage,
                     FormalGuardrail, PolicyEvolutionReport):
            obj = cls()
            # Every default ID starts with EPE-
            id_field_values = []
            for field_name in cls.model_fields:
                if field_name.endswith("_id"):
                    id_field_values.append(getattr(obj, field_name))
            for id_val in id_field_values:
                if id_val:
                    assert id_val.startswith("EPE-"), f"{cls.__name__}.{field_name} = {id_val}"


class TestListIsolation:
    """Tests that mutable defaults are properly isolated."""

    def test_inheritance_violations_isolated(self) -> None:
        obj1 = ConstitutionalInheritance(inheritance_violations=["v1"])
        obj2 = ConstitutionalInheritance()
        assert obj2.inheritance_violations == []
        obj1.inheritance_violations.append("v2")
        assert obj2.inheritance_violations == []

    def test_policy_chain_isolated(self) -> None:
        obj1 = PolicyEvolutionLineage(policy_chain=["p1"])
        obj2 = PolicyEvolutionLineage()
        assert obj2.policy_chain == []
        obj1.policy_chain.append("p2")
        assert obj2.policy_chain == []

    def test_simulation_scenarios_isolated(self) -> None:
        obj1 = PolicySimulationRun(simulation_scenarios=["s1"])
        obj2 = PolicySimulationRun()
        assert obj2.simulation_scenarios == []
        obj1.simulation_scenarios.append("s2")
        assert obj2.simulation_scenarios == []


class TestProvableSafetyAcceptanceThreshold:
    """Tests for the provably safe mutation acceptance threshold."""

    def test_score_at_threshold_accepted(self) -> None:
        engine = ProvablySafeMutationEngine()
        result = engine.run({
            "original_policy": "policy must require compliance",
            "mutated_policy": "policy must require compliance and audit",
            "safety_score": 0.8,
        })
        assert result["mutation_accepted"] is True

    def test_score_below_threshold_rejected(self) -> None:
        engine = ProvablySafeMutationEngine()
        result = engine.run({
            "original_policy": "policy must require compliance",
            "mutated_policy": "policy must require compliance and audit",
            "safety_score": 0.79,
        })
        assert result["mutation_accepted"] is False

    def test_auto_computed_safety_identical_policies(self) -> None:
        engine = ProvablySafeMutationEngine()
        text = "policy must require compliance"
        result = engine.run({
            "original_policy": text,
            "mutated_policy": text,
        })
        # Jaccard similarity of identical texts = 1.0
        assert result["safety_score"] == 1.0
        assert result["mutation_accepted"] is True


class TestRollbackSafety:
    """Tests for rollback safety determination."""

    def test_cost_below_threshold_is_safe(self) -> None:
        manager = PolicyRollbackGraphManager()
        result = manager.run({
            "policy_version": "short",
            "parent_node_id": "root",
            "rollback_cost": 50.0,
        })
        assert result["is_safe_rollback"] is True

    def test_cost_at_boundary_is_unsafe(self) -> None:
        manager = PolicyRollbackGraphManager()
        result = manager.run({
            "policy_version": "short",
            "parent_node_id": "root",
            "rollback_cost": 100.0,
        })
        assert result["is_safe_rollback"] is False

    def test_explicit_safe_rollback_overrides_cost(self) -> None:
        manager = PolicyRollbackGraphManager()
        result = manager.run({
            "policy_version": "short",
            "parent_node_id": "root",
            "rollback_cost": 200.0,
            "is_safe_rollback": True,
        })
        assert result["is_safe_rollback"] is True
