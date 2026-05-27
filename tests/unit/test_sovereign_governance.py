"""tests/unit/test_sovereign_governance.py — tests for sovereign governance core"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from sovereign.governance.schemas import (
    SovereignPolicyState,
    ComplianceMatrix,
    GovernanceLineage,
    RegulatoryRiskAssessment,
    RegionalGovernancePartition,
    CrossBorderEnforcementRecord,
    SignedGovernanceManifest,
    SovereignGovernanceReport,
)
from sovereign.governance.policy_orchestrator import SovereignPolicyOrchestrator
from sovereign.governance.compliance_intelligence import RegulatoryComplianceIntelligence
from sovereign.governance.sovereignty_validator import AISovereigntyValidator
from sovereign.governance.regional_partitioner import RegionalGovernancePartitioner
from sovereign.governance.cross_border_enforcer import CrossBorderPolicyEnforcer
from sovereign.governance.governance_ledger import ImmutableGovernanceLedger
from sovereign.governance.engine import SovereignGovernanceEngine
from sovereign.governance.reporter import SovereignGovernanceReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestSovereignGovernanceSchemas:
    def test_policy_state_defaults(self):
        ps = SovereignPolicyState(policy_id="SVG-001")
        assert ps.jurisdiction == "global"
        assert ps.enforcement_status == "active"

    def test_compliance_matrix_defaults(self):
        cm = ComplianceMatrix(matrix_id="CM-001")
        assert cm.compliance_score_pct == 100.0

    def test_governance_lineage_defaults(self):
        gl = GovernanceLineage(lineage_id="GL-001")
        assert gl.propagation_depth == 0

    def test_regulatory_risk_defaults(self):
        rra = RegulatoryRiskAssessment(assessment_id="RRA-001")
        assert rra.severity_score == 0.0

    def test_regional_partition_defaults(self):
        rp = RegionalGovernancePartition(partition_id="RP-001")
        assert rp.partition_health == "healthy"

    def test_cross_border_defaults(self):
        cb = CrossBorderEnforcementRecord(enforcement_id="CB-001")
        assert cb.enforcement_status == "pending"

    def test_manifest_defaults(self):
        sm = SignedGovernanceManifest(manifest_id="SM-001")
        assert sm.signature_algorithm == "SHA-256"

    def test_report_version(self):
        report = SovereignGovernanceReport(report_id="SVG-TEST")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# SovereignPolicyOrchestrator
# ---------------------------------------------------------------------------

class TestSovereignPolicyOrchestrator:
    def test_orchestrate(self):
        orchestrator = SovereignPolicyOrchestrator()
        result = orchestrator.orchestrate({
            "policies": [{"name": "data-residency", "target_regions": 5}],
            "jurisdiction": "eu",
        })
        assert result["policies_orchestrated"] == 1
        assert result["jurisdiction"] == "eu"

    def test_to_schema(self):
        orchestrator = SovereignPolicyOrchestrator()
        result = orchestrator.orchestrate({
            "policies": [{"name": "ai-ethics", "target_regions": 3}],
            "jurisdiction": "global",
        })
        schema = orchestrator.to_schema(result)
        assert isinstance(schema, SovereignPolicyState)
        assert schema.jurisdiction == "global"

    def test_orchestrate_empty(self):
        orchestrator = SovereignPolicyOrchestrator()
        result = orchestrator.orchestrate({})
        assert result["policies_orchestrated"] == 0


# ---------------------------------------------------------------------------
# RegulatoryComplianceIntelligence
# ---------------------------------------------------------------------------

class TestRegulatoryComplianceIntelligence:
    def test_analyze(self):
        rci = RegulatoryComplianceIntelligence()
        result = rci.analyze({
            "governed_regions": ["us", "eu", "apac"],
            "regulatory_frameworks": {"gdpr": "active", "ccpa": "active"},
            "violations": 1,
        })
        assert result["compliance_score_pct"] == 50.0

    def test_to_schema(self):
        rci = RegulatoryComplianceIntelligence()
        result = rci.analyze({"governed_regions": ["us"], "regulatory_frameworks": {"gdpr": "active"}})
        schema = rci.to_schema(result)
        assert isinstance(schema, ComplianceMatrix)


# ---------------------------------------------------------------------------
# AISovereigntyValidator
# ---------------------------------------------------------------------------

class TestAISovereigntyValidator:
    def test_validate_compliant(self):
        validator = AISovereigntyValidator()
        result = validator.validate({"region": "eu", "data_residency": "compliant"})
        assert result["risk_category"] == "compliant"

    def test_validate_high_risk(self):
        validator = AISovereigntyValidator()
        result = validator.validate({"region": "us", "data_residency": "non_compliant", "cross_border_transfers": 5})
        assert result["risk_category"] == "high_risk"

    def test_to_schema(self):
        validator = AISovereigntyValidator()
        result = validator.validate({"region": "apac"})
        schema = validator.to_schema(result)
        assert isinstance(schema, RegulatoryRiskAssessment)


# ---------------------------------------------------------------------------
# RegionalGovernancePartitioner
# ---------------------------------------------------------------------------

class TestRegionalGovernancePartitioner:
    def test_partition(self):
        partitioner = RegionalGovernancePartitioner()
        result = partitioner.partition({
            "regions": ["us-east", "eu-west", "ap-south"],
            "policies_per_region": 10,
        })
        assert result["total_partitions"] == 3

    def test_to_schema(self):
        partitioner = RegionalGovernancePartitioner()
        result = partitioner.partition({
            "regions": ["us-east"],
            "policies_per_region": 5,
        })
        schema = partitioner.to_schema(result)
        assert isinstance(schema, RegionalGovernancePartition)


# ---------------------------------------------------------------------------
# CrossBorderPolicyEnforcer
# ---------------------------------------------------------------------------

class TestCrossBorderPolicyEnforcer:
    def test_enforce(self):
        enforcer = CrossBorderPolicyEnforcer()
        result = enforcer.enforce({
            "source_region": "eu-west",
            "target_regions": ["us-east", "ap-south"],
            "policy_ref": "GDPR-Data-Residency",
        })
        assert result["total_enforcements"] == 2

    def test_to_schema(self):
        enforcer = CrossBorderPolicyEnforcer()
        result = enforcer.enforce({
            "source_region": "eu-west",
            "target_regions": ["us-east"],
            "policy_ref": "AI-Ethics",
        })
        schema = enforcer.to_schema(result)
        assert isinstance(schema, CrossBorderEnforcementRecord)


# ---------------------------------------------------------------------------
# ImmutableGovernanceLedger
# ---------------------------------------------------------------------------

class TestImmutableGovernanceLedger:
    def test_record(self):
        ledger = ImmutableGovernanceLedger()
        result = ledger.record({"entry_content": "sovereign policy v1", "signatory_region": "eu"})
        assert len(result["signature_value"]) == 64
        assert len(result["ledger_entry_hash"]) == 64

    def test_to_manifest(self):
        ledger = ImmutableGovernanceLedger()
        result = ledger.record({"entry_content": "test", "signatory_region": "global"})
        manifest = ledger.to_manifest(result)
        assert isinstance(manifest, SignedGovernanceManifest)

    def test_trace_lineage(self):
        ledger = ImmutableGovernanceLedger()
        result = ledger.trace_lineage({
            "source_policy_id": "POL-001",
            "propagated_to_regions": ["us-east", "eu-west"],
            "parent_hashes": ["hash1", "hash2"],
        })
        assert result["propagation_depth"] == 2

    def test_to_lineage(self):
        ledger = ImmutableGovernanceLedger()
        result = ledger.trace_lineage({"source_policy_id": "POL-001"})
        lineage = ledger.to_lineage(result)
        assert isinstance(lineage, GovernanceLineage)


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestSovereignGovernanceEngine:
    def test_singleton(self):
        e1 = SovereignGovernanceEngine.get_instance()
        e2 = SovereignGovernanceEngine.get_instance()
        assert e1 is e2
        SovereignGovernanceEngine.reset_instance()

    def test_assess(self):
        engine = SovereignGovernanceEngine()
        report = engine.assess(data={
            "policy_data": {"policies": [{"name": "data-sovereignty", "target_regions": 5}], "jurisdiction": "eu"},
            "compliance_data": {"governed_regions": ["us", "eu"], "regulatory_frameworks": {"gdpr": "active"}},
            "sovereignty_data": {"region": "eu", "data_residency": "compliant"},
            "partition_data": {"regions": ["us-east", "eu-west"], "policies_per_region": 5},
            "cross_border_data": {"source_region": "eu", "target_regions": ["us"], "policy_ref": "GDPR"},
            "ledger_data": {"entry_content": "policy-v1", "signatory_region": "eu"},
            "lineage_data": {"source_policy_id": "POL-001", "propagated_to_regions": ["us-east"]},
        })
        assert isinstance(report, SovereignGovernanceReport)
        assert len(report.policy_states) == 1
        assert len(report.compliance_matrices) == 1
        assert len(report.regulatory_risk_assessments) == 1
        assert len(report.regional_partitions) == 2
        assert len(report.cross_border_records) == 1
        assert len(report.signed_manifests) == 1
        assert len(report.governance_lineages) == 1
        SovereignGovernanceEngine.reset_instance()

    def test_assess_empty(self):
        engine = SovereignGovernanceEngine()
        report = engine.assess({})
        assert isinstance(report, SovereignGovernanceReport)
        assert report.summary == "No sovereign data available"
        SovereignGovernanceEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestSovereignGovernanceReporter:
    def _make_report(self) -> SovereignGovernanceReport:
        ps = SovereignPolicyState(policy_id="SVG-POL-001", policy_name="data-sovereignty", jurisdiction="eu")
        cm = ComplianceMatrix(matrix_id="SVG-CM-001", compliance_score_pct=95.0)
        return SovereignGovernanceReport(
            report_id="SVG-TEST-001",
            policy_states=[ps],
            compliance_matrices=[cm],
            summary="Test sovereign report.",
            overall_sovereignty_score=95.0,
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SovereignGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "SVG-TEST-001"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SovereignGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Sovereign Governance Report" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SovereignGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content

    def test_export_grafana_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SovereignGovernanceReporter(output_dir=tmpdir)
            path = reporter.export_grafana_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
