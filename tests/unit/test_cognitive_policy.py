"""tests/unit/test_cognitive_policy.py — tests for policy intelligence layer"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from cognitive.policy.schemas import (
    PolicyReasoning,
    PolicyConflictAnalysis,
    PolicyPropagationSimulation,
    GovernanceImpactAnalysis,
    SemanticPolicyValidation,
    PolicyDependencyGraph,
    PolicyIntelligenceReport,
)
from cognitive.policy.reasoner import PolicyReasoner
from cognitive.policy.conflict_analyzer import PolicyConflictAnalyzer
from cognitive.policy.propagation_simulator import PropagationSimulator
from cognitive.policy.governance_impact import GovernanceImpactAnalyzer
from cognitive.policy.semantic_validator import SemanticPolicyValidator
from cognitive.policy.dependency_grapher import PolicyDependencyGrapher
from cognitive.policy.engine import PolicyIntelligenceEngine
from cognitive.policy.reporter import PolicyIntelligenceReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestPolicySchemas:
    def test_reasoning_defaults(self):
        r = PolicyReasoning(reasoning_id="PR-001", policy_ref="POL-001")
        assert r.reasoning_type == "compliance"
        assert r.confidence == 50.0
        assert r.evidence == []

    def test_conflict_defaults(self):
        c = PolicyConflictAnalysis(analysis_id="CA-001")
        assert c.conflicting_policies == []
        assert c.conflict_type == "direct"
        assert c.severity == "medium"

    def test_propagation_defaults(self):
        ps = PolicyPropagationSimulation(simulation_id="PS-001", source_policy="POL-001")
        assert ps.affected_regions == []
        assert ps.propagation_depth == 0

    def test_governance_impact_defaults(self):
        gi = GovernanceImpactAnalysis(analysis_id="GI-001", policy_change="change-1")
        assert gi.affected_domains == []
        assert gi.risk_increase_pct == 0.0
        assert gi.compliance_shift == 0.0

    def test_validation_defaults(self):
        sv = SemanticPolicyValidation(validation_id="SV-001", policy_ref="POL-001")
        assert sv.valid is True
        assert sv.semantic_errors == []

    def test_dependency_graph_defaults(self):
        dg = PolicyDependencyGraph(graph_id="DG-001")
        assert dg.nodes == []
        assert dg.edges == []
        assert dg.cyclic_dependencies == []

    def test_report_version(self):
        report = PolicyIntelligenceReport(report_id="CP-TEST")
        assert report.__version__ == "1.0.0"
        assert report.overall_policy_health == 50.0


# ---------------------------------------------------------------------------
# PolicyReasoner
# ---------------------------------------------------------------------------

class TestPolicyReasoner:
    def test_reason_compliant(self):
        reasoner = PolicyReasoner()
        result = reasoner.reason(
            policy={"policy_id": "POL-001", "text": "All services must use HTTPS", "constraints": [
                {"field": "https_enabled", "expected": True},
            ]},
            context={"https_enabled": True},
        )
        assert result["confidence"] == 100.0
        assert "compliant" in result["conclusion"]

    def test_reason_non_compliant(self):
        reasoner = PolicyReasoner()
        result = reasoner.reason(
            policy={"policy_id": "POL-002", "text": "Minimum reliability 99.9%", "constraints": [
                {"field": "reliability", "expected": 99.9},
            ]},
            context={"reliability": 95.0},
        )
        assert result["confidence"] < 100.0
        assert "non-compliant" in result["conclusion"].lower()

    def test_reason_with_signature(self):
        reasoner = PolicyReasoner()
        result = reasoner.reason(
            policy={"policy_id": "POL-003", "text": "Policy text", "constraints": []},
            context={},
        )
        assert len(result["signature"]) == 32

    def test_to_schema(self):
        reasoner = PolicyReasoner()
        result = reasoner.reason(
            policy={"policy_id": "POL-004", "text": "Test", "constraints": []},
            context={},
        )
        schema = reasoner.to_schema(result)
        assert isinstance(schema, PolicyReasoning)
        assert schema.policy_ref == "POL-004"


# ---------------------------------------------------------------------------
# PolicyConflictAnalyzer
# ---------------------------------------------------------------------------

class TestPolicyConflictAnalyzer:
    def test_detect_direct_conflict(self):
        analyzer = PolicyConflictAnalyzer()
        conflicts = analyzer.analyze([
            {"policy_id": "P1", "domain": "security", "rule": "must encrypt all data", "priority": "high"},
            {"policy_id": "P2", "domain": "security", "rule": "must not encrypt legacy data", "priority": "high"},
        ])
        assert len(conflicts) == 1
        assert conflicts[0]["conflict_type"] == "direct"

    def test_no_conflict_different_domains(self):
        analyzer = PolicyConflictAnalyzer()
        conflicts = analyzer.analyze([
            {"policy_id": "P1", "domain": "security", "rule": "must encrypt data"},
            {"policy_id": "P2", "domain": "cost", "rule": "must reduce spending"},
        ])
        assert len(conflicts) == 0

    def test_temporal_conflict(self):
        analyzer = PolicyConflictAnalyzer()
        conflicts = analyzer.analyze([
            {"policy_id": "P1", "domain": "compliance", "rule": "must report monthly", "effective_date": "2026-01-01"},
            {"policy_id": "P2", "domain": "compliance", "rule": "must report weekly", "effective_date": "2026-06-01"},
        ])
        assert len(conflicts) >= 1

    def test_to_schema(self):
        analyzer = PolicyConflictAnalyzer()
        conflicts = analyzer.analyze([
            {"policy_id": "P1", "domain": "security", "rule": "must encrypt all data", "priority": "critical"},
            {"policy_id": "P2", "domain": "security", "rule": "must not encrypt legacy data", "priority": "high"},
        ])
        schema = analyzer.to_schema(conflicts[0])
        assert isinstance(schema, PolicyConflictAnalysis)
        assert len(schema.resolution_options) > 0


# ---------------------------------------------------------------------------
# PropagationSimulator
# ---------------------------------------------------------------------------

class TestPropagationSimulator:
    def test_simulate_propagation(self):
        simulator = PropagationSimulator()
        result = simulator.simulate(
            source_policy="POL-A",
            dependency_graph={"POL-A": ["POL-B", "POL-C"], "POL-B": ["POL-D"]},
            region_weights={"POL-B": 30.0, "POL-C": 20.0, "POL-D": 40.0},
        )
        assert result["propagation_depth"] >= 2
        assert result["estimated_impact_score"] > 0
        assert len(result["propagation_path"]) > 0

    def test_simulate_missing_source(self):
        simulator = PropagationSimulator()
        result = simulator.simulate(
            source_policy="POL-X",
            dependency_graph={"POL-A": ["POL-B"]},
        )
        assert result["estimated_impact_score"] == 0.0
        assert result["propagation_depth"] == 0

    def test_simulate_no_dependencies(self):
        simulator = PropagationSimulator()
        result = simulator.simulate(source_policy="POL-A")
        assert result["estimated_impact_score"] == 0.0

    def test_to_schema(self):
        simulator = PropagationSimulator()
        result = simulator.simulate(
            source_policy="POL-A",
            dependency_graph={"POL-A": ["POL-B"]},
            region_weights={"POL-B": 50.0},
        )
        schema = simulator.to_schema(result)
        assert isinstance(schema, PolicyPropagationSimulation)
        assert schema.source_policy == "POL-A"


# ---------------------------------------------------------------------------
# GovernanceImpactAnalyzer
# ---------------------------------------------------------------------------

class TestGovernanceImpactAnalyzer:
    def test_analyze_impact(self):
        analyzer = GovernanceImpactAnalyzer()
        result = analyzer.analyze(
            policy_change="Increase minimum reliability from 99.5 to 99.9",
            current_state={"reliability": 99.5},
            proposed_state={"reliability": 99.9},
        )
        assert len(result["affected_domains"]) > 0
        assert result["risk_increase_pct"] > 0

    def test_analyze_no_change(self):
        analyzer = GovernanceImpactAnalyzer()
        result = analyzer.analyze(
            policy_change="No effective change",
            current_state={"reliability": 99.9},
            proposed_state={"reliability": 99.9},
        )
        assert len(result["affected_domains"]) == 0

    def test_to_schema(self):
        analyzer = GovernanceImpactAnalyzer()
        result = analyzer.analyze(
            policy_change="Test change",
            current_state={"security": 80},
            proposed_state={"security": 95},
        )
        schema = analyzer.to_schema(result)
        assert isinstance(schema, GovernanceImpactAnalysis)
        assert schema.policy_change == "Test change"


# ---------------------------------------------------------------------------
# SemanticPolicyValidator
# ---------------------------------------------------------------------------

class TestSemanticPolicyValidator:
    def test_validate_valid_policy(self):
        validator = SemanticPolicyValidator()
        result = validator.validate({
            "policy_id": "POL-001",
            "domain": "security",
            "rule": "All services must use TLS 1.3 or higher for encryption",
        })
        assert result["valid"] is True

    def test_validate_missing_required_field(self):
        validator = SemanticPolicyValidator()
        result = validator.validate({"policy_id": "POL-002"})
        assert result["valid"] is False
        assert len(result["semantic_errors"]) > 0

    def test_validate_unknown_domain(self):
        validator = SemanticPolicyValidator()
        result = validator.validate({
            "policy_id": "POL-003", "domain": "unknown-domain", "rule": "Some rule text here for validation"
        })
        assert len(result["warnings"]) >= 1

    def test_batch_validate(self):
        validator = SemanticPolicyValidator()
        results = validator.batch_validate([
            {"policy_id": "P1", "domain": "security", "rule": "must use HTTPS"},
            {"policy_id": "P2"},
        ])
        assert len(results) == 2
        assert results[0]["valid"] is True
        assert results[1]["valid"] is False

    def test_to_schema(self):
        validator = SemanticPolicyValidator()
        result = validator.validate({
            "policy_id": "POL-001", "domain": "security",
            "rule": "All services must use HTTPS for all endpoints",
        })
        schema = validator.to_schema(result)
        assert isinstance(schema, SemanticPolicyValidation)
        assert schema.policy_ref == "POL-001"


# ---------------------------------------------------------------------------
# PolicyDependencyGrapher
# ---------------------------------------------------------------------------

class TestPolicyDependencyGrapher:
    def test_build_graph(self):
        grapher = PolicyDependencyGrapher()
        result = grapher.build_graph(
            policies=[{"policy_id": "P1"}, {"policy_id": "P2"}, {"policy_id": "P3"}],
            dependencies={"P1": ["P2", "P3"], "P2": ["P3"]},
        )
        assert len(result["nodes"]) == 3
        assert len(result["edges"]) == 3
        assert "P1" in result["root_policies"]
        assert "P3" in result["leaf_policies"]

    def test_detect_cycle(self):
        grapher = PolicyDependencyGrapher()
        result = grapher.build_graph(
            policies=[{"policy_id": "P1"}, {"policy_id": "P2"}],
            dependencies={"P1": ["P2"], "P2": ["P1"]},
        )
        assert len(result["cyclic_dependencies"]) > 0

    def test_no_cycle_acyclic(self):
        grapher = PolicyDependencyGrapher()
        result = grapher.build_graph(
            dependencies={"P1": ["P2"], "P2": ["P3"]},
        )
        assert len(result["cyclic_dependencies"]) == 0

    def test_to_schema(self):
        grapher = PolicyDependencyGrapher()
        result = grapher.build_graph(
            policies=[{"policy_id": "P1"}, {"policy_id": "P2"}],
            dependencies={"P1": ["P2"]},
        )
        schema = grapher.to_schema(result)
        assert isinstance(schema, PolicyDependencyGraph)
        assert len(schema.nodes) == 2


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestPolicyIntelligenceEngine:
    def test_singleton(self):
        e1 = PolicyIntelligenceEngine.get_instance()
        e2 = PolicyIntelligenceEngine.get_instance()
        assert e1 is e2
        PolicyIntelligenceEngine.reset_instance()

    def test_assess_with_policies(self):
        engine = PolicyIntelligenceEngine()
        report = engine.assess(data={
            "policies": [
                {"policy_id": "POL-001", "domain": "security", "text": "Test policy", "rule": "must use HTTPS", "constraints": []},
                {"policy_id": "POL-002", "domain": "security", "text": "Another policy", "rule": "must not use HTTP", "constraints": []},
            ],
            "context": {},
        })
        assert isinstance(report, PolicyIntelligenceReport)
        assert len(report.reasoning_records) == 2
        assert len(report.semantic_validations) == 2
        assert len(report.summary) > 0
        PolicyIntelligenceEngine.reset_instance()

    def test_assess_full_pipeline(self):
        engine = PolicyIntelligenceEngine()
        report = engine.assess(data={
            "policies": [
                {"policy_id": "POL-A", "domain": "security", "text": "P1", "rule": "must encrypt data", "constraints": [{"field": "encryption", "expected": True}], "priority": "high"},
                {"policy_id": "POL-B", "domain": "security", "text": "P2", "rule": "must not encrypt legacy", "constraints": [], "priority": "high"},
            ],
            "context": {"encryption": True},
            "source_policy": "POL-A",
            "dependency_graph": {"POL-A": ["POL-B"]},
            "region_weights": {"POL-B": 40.0},
            "policy_change": "Encryption mandate expanded",
            "current_state": {"encryption": 80},
            "proposed_state": {"encryption": 100},
            "dependencies": {"POL-A": ["POL-B"]},
        })
        assert isinstance(report, PolicyIntelligenceReport)
        assert len(report.reasoning_records) == 2
        assert len(report.propagation_simulations) == 1
        assert len(report.governance_impacts) == 1
        assert len(report.dependency_graphs) == 1
        PolicyIntelligenceEngine.reset_instance()

    def test_assess_empty(self):
        engine = PolicyIntelligenceEngine()
        report = engine.assess({})
        assert isinstance(report, PolicyIntelligenceReport)
        assert report.summary == "No data available"
        PolicyIntelligenceEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestPolicyIntelligenceReporter:
    def _make_report(self) -> PolicyIntelligenceReport:
        reasoning = [
            PolicyReasoning(reasoning_id="PR-001", policy_ref="POL-A",
                          conclusion="Policy is compliant", confidence=95.0, signature="abcd1234"),
        ]
        conflicts = [
            PolicyConflictAnalysis(analysis_id="CA-001", conflicting_policies=["POL-A", "POL-B"],
                                   conflict_type="direct", severity="high"),
        ]
        validations = [
            SemanticPolicyValidation(validation_id="SV-001", policy_ref="POL-A", valid=True),
        ]
        return PolicyIntelligenceReport(
            report_id="CP-TEST-001",
            reasoning_records=reasoning,
            conflict_analyses=conflicts,
            semantic_validations=validations,
            summary="Test policy intelligence report.",
            overall_policy_health=85.0,
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = PolicyIntelligenceReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "CP-TEST-001"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = PolicyIntelligenceReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Policy Intelligence Report" in content
            assert "POL-A" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = PolicyIntelligenceReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert "Policy Intelligence Report" in content
