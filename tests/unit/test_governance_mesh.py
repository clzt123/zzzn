"""tests/unit/test_governance_mesh.py — tests for global governance mesh"""

from __future__ import annotations

import os
import tempfile

import pytest

from governance.mesh.schemas import (
    CrossRegionComplianceAudit,
    DistributedPolicy,
    FederatedApprovalWorkflow,
    GovernanceConflict,
    GovernanceMeshReport,
    PolicyDriftDetection,
    PolicyLineageEntry,
    RegionalGovernanceValidation,
    SignedGovernanceManifest,
)
from governance.mesh.propagation import PolicyPropagator
from governance.mesh.validation import RegionalGovernanceValidator
from governance.mesh.compliance import CrossRegionComplianceAuditor
from governance.mesh.drift import PolicyDriftDetector
from governance.mesh.conflict import GovernanceConflictResolver
from governance.mesh.approval import FederatedApprovalEngine
from governance.mesh.manifest import GovernanceManifestSigner
from governance.mesh.lineage import PolicyLineageTracker
from governance.mesh.engine import GovernanceMeshEngine
from governance.mesh.reporter import GovernanceMeshReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestGovernanceMeshSchemas:
    def test_policy_defaults(self):
        p = DistributedPolicy(policy_id="POL-001")
        assert p.policy_type == "custom"
        assert p.version == 1
        assert p.active is True
        assert p.signed is False

    def test_policy_types(self):
        for ptype in ("schema", "security", "quality", "operational", "custom"):
            p = DistributedPolicy(policy_id="P1", policy_type=ptype)
            assert p.policy_type == ptype

    def test_report_version(self):
        report = GovernanceMeshReport(report_id="GM-001")
        assert report.__version__ == "1.0.0"
        assert report.mesh_health == "unknown"


# ---------------------------------------------------------------------------
# Propagation
# ---------------------------------------------------------------------------

class TestPolicyPropagator:
    def test_propagate_new(self):
        prop = PolicyPropagator()
        policy = prop.propagate("POL-001", "us-east-1", ["eu-west-1", "ap-southeast-1"])
        assert policy.policy_id == "POL-001"
        assert policy.source_region == "us-east-1"
        assert policy.version == 1
        assert "eu-west-1" in policy.propagated_regions
        assert "ap-southeast-1" in policy.propagated_regions

    def test_propagation_status(self):
        prop = PolicyPropagator()
        prop.propagate("POL-001", "us-east-1", ["eu-west-1", "ap-southeast-1"])
        status = prop.get_propagation_status("POL-001")
        assert status == {"eu-west-1": True, "ap-southeast-1": True}

    def test_propagate_existing(self):
        prop = PolicyPropagator()
        prop.propagate("POL-001", "us-east-1", ["eu-west-1"])
        policy = prop.propagate("POL-001", "us-east-1", ["ap-southeast-1"])
        assert policy.version == 2
        assert len(policy.propagated_regions) == 2


# ---------------------------------------------------------------------------
# Validation
# ---------------------------------------------------------------------------

class TestRegionalGovernanceValidator:
    def test_compliant(self):
        val = RegionalGovernanceValidator()
        result = val.validate("us-east-1", "POL-001", {"violations": []})
        assert result.compliance_status == "compliant"

    def test_non_compliant(self):
        val = RegionalGovernanceValidator()
        result = val.validate("eu-west-1", "POL-001", {
            "violations": ["v1", "v2", "v3", "v4"]
        })
        assert result.compliance_status == "non_compliant"

    def test_partial(self):
        val = RegionalGovernanceValidator()
        result = val.validate("ap-southeast-1", "POL-001", {
            "violations": ["v1", "v2"]
        })
        assert result.compliance_status == "partial"

    def test_exempt(self):
        val = RegionalGovernanceValidator()
        result = val.validate("us-east-1", "POL-001", {
            "violations": [], "exempt": True
        })
        assert result.compliance_status == "exempt"

    def test_get_validation(self):
        val = RegionalGovernanceValidator()
        result = val.validate("us-east-1", "POL-001")
        retrieved = val.get_validation(result.validation_id)
        assert retrieved is not None
        assert retrieved.validation_id == result.validation_id


# ---------------------------------------------------------------------------
# Compliance
# ---------------------------------------------------------------------------

class TestCrossRegionComplianceAuditor:
    def test_audit(self):
        auditor = CrossRegionComplianceAuditor()
        audit = auditor.audit(
            regions=["us-east-1", "eu-west-1", "ap-southeast-1"],
            policies=["POL-SCHEMA-001"],
        )
        assert 0.0 <= audit.compliance_pct <= 100.0
        assert len(audit.regions_audited) == 3


# ---------------------------------------------------------------------------
# Drift
# ---------------------------------------------------------------------------

class TestPolicyDriftDetector:
    def test_detect(self):
        detector = PolicyDriftDetector()
        result = detector.detect(
            "us-east-1", "eu-west-1", "POL-001",
            versions_a={"version": 5, "content_hash": "abc"},
            versions_b={"version": 4, "content_hash": "def"},
        )
        assert result.policy_id == "POL-001"
        assert result.region_a == "us-east-1"
        assert result.region_b == "eu-west-1"
        assert 0.0 <= result.divergence_score <= 1.0

    def test_detect_all(self):
        detector = PolicyDriftDetector()
        policies_by_region = {
            "us-east-1": {
                "POL-001": {"version": 5},
                "POL-002": {"version": 3},
            },
            "eu-west-1": {
                "POL-001": {"version": 4},
                "POL-002": {"version": 3},
            },
        }
        results = detector.detect_all(policies_by_region)
        assert len(results) >= 2  # 2 policies x 1 region pair


# ---------------------------------------------------------------------------
# Conflict
# ---------------------------------------------------------------------------

class TestGovernanceConflictResolver:
    def test_detect_and_resolve(self):
        resolver = GovernanceConflictResolver()
        conflict = resolver.detect_conflict(
            "POL-001",
            ["us-east-1", "eu-west-1"],
            {"us-east-1": 5, "eu-west-1": 3},
        )
        assert conflict is not None
        assert conflict.severity == "high"
        assert conflict.resolution_status == "open"

        resolved = resolver.resolve(conflict.conflict_id, "Synced to v5")
        assert resolved.resolution_status == "resolved"

    def test_no_conflict(self):
        resolver = GovernanceConflictResolver()
        conflict = resolver.detect_conflict(
            "POL-001",
            ["us-east-1", "eu-west-1"],
            {"us-east-1": 5, "eu-west-1": 5},
        )
        assert conflict is None

    def test_list_active(self):
        resolver = GovernanceConflictResolver()
        c1 = resolver.detect_conflict("P1", ["r1", "r2"], {"r1": 5, "r2": 3})
        c2 = resolver.detect_conflict("P2", ["r1", "r2"], {"r1": 3, "r2": 1})
        assert len(resolver.list_active()) == 2
        resolver.resolve(c1.conflict_id)
        assert len(resolver.list_active()) == 1


# ---------------------------------------------------------------------------
# Approval
# ---------------------------------------------------------------------------

class TestFederatedApprovalEngine:
    def test_create_and_approve(self):
        engine = FederatedApprovalEngine()
        wf = engine.create_workflow("POL-001", 2, ["alice", "bob", "carol"])
        assert wf.status == "pending"

        engine.approve(wf.workflow_id, "alice")
        engine.approve(wf.workflow_id, "bob")
        updated = engine.approve(wf.workflow_id, "carol")
        # Should auto-transition after 2nd approval
        assert updated.status == "approved"
        assert updated.received_approvals == 3

    def test_reject(self):
        engine = FederatedApprovalEngine()
        wf = engine.create_workflow("POL-002", 2, ["alice", "bob"])
        engine.reject(wf.workflow_id, "alice", "Needs review")
        updated = engine.status(wf.workflow_id)
        assert updated.status == "rejected"


# ---------------------------------------------------------------------------
# Manifest
# ---------------------------------------------------------------------------

class TestGovernanceManifestSigner:
    def test_sign_and_verify(self):
        signer = GovernanceManifestSigner()
        manifest = signer.sign(
            "us-east-1",
            ["POL-001", "POL-002"],
            "governance@org.com",
        )
        assert manifest.region_id == "us-east-1"
        assert len(manifest.policy_ids) == 2
        assert manifest.signature_hash != ""

        # Verify
        assert signer.verify(manifest.manifest_id) is True

    def test_verify_missing(self):
        signer = GovernanceManifestSigner()
        assert signer.verify("nonexistent") is False


# ---------------------------------------------------------------------------
# Lineage
# ---------------------------------------------------------------------------

class TestPolicyLineageTracker:
    def test_record_and_chain(self):
        tracker = PolicyLineageTracker()
        e1 = tracker.record("POL-001", "created", "us-east-1", "hash-001")
        e2 = tracker.record("POL-001", "propagated", "eu-west-1", "hash-002")
        e3 = tracker.record("POL-001", "updated", "us-east-1", "hash-003")

        chain = tracker.get_chain("POL-001")
        assert len(chain) == 3
        assert chain[0].action == "created"
        assert chain[1].action == "propagated"
        assert chain[2].action == "updated"

        # Verify hash chain: each entry's previous_hash should match prior entry's content_hash
        assert chain[1].previous_hash == "hash-001"
        assert chain[2].previous_hash == "hash-002"

    def test_verify_chain(self):
        tracker = PolicyLineageTracker()
        tracker.record("POL-001", "created", "us-east-1", "hash-a")
        tracker.record("POL-001", "updated", "us-east-1", "hash-b")
        assert tracker.verify_chain("POL-001") is True

    def test_empty_chain_verify(self):
        tracker = PolicyLineageTracker()
        assert tracker.verify_chain("nonexistent") is True  # empty chain is valid


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestGovernanceMeshEngine:
    def test_singleton(self):
        e1 = GovernanceMeshEngine.get_instance()
        e2 = GovernanceMeshEngine.get_instance()
        assert e1 is e2
        GovernanceMeshEngine.reset_instance()

    def test_govern_empty(self):
        engine = GovernanceMeshEngine()
        report = engine.govern()
        assert isinstance(report, GovernanceMeshReport)
        assert report.mesh_health == "unknown"
        GovernanceMeshEngine.reset_instance()

    def test_govern_with_data(self):
        engine = GovernanceMeshEngine()
        report = engine.govern(data={
            "policies": [
                {"policy_id": "POL-001", "source_region": "us-east-1",
                 "target_regions": ["eu-west-1"]},
            ],
            "validations": [
                {"region_id": "us-east-1", "policy_id": "POL-001",
                 "compliance_data": {"violations": []}},
            ],
            "workflows": [
                {"policy_id": "POL-001", "required_approvals": 2,
                 "approvers": ["alice", "bob"], "approve_by": ["alice", "bob"]},
            ],
        })
        assert len(report.policies) == 1
        assert len(report.validations) == 1
        assert len(report.workflows) == 1
        assert report.mesh_health == "healthy"
        GovernanceMeshEngine.reset_instance()

    def test_govern_critical(self):
        engine = GovernanceMeshEngine()
        report = engine.govern(data={
            "validations": [
                {"region_id": "r1", "policy_id": "P1", "compliance_data": {"violations": ["v1", "v2", "v3", "v4"]}},
                {"region_id": "r2", "policy_id": "P1", "compliance_data": {"violations": ["v1", "v2", "v3", "v4"]}},
                {"region_id": "r3", "policy_id": "P1", "compliance_data": {"violations": ["v1", "v2", "v3", "v4"]}},
                {"region_id": "r4", "policy_id": "P1", "compliance_data": {"violations": ["v1", "v2", "v3", "v4"]}},
            ],
        })
        assert report.mesh_health == "critical"
        GovernanceMeshEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestGovernanceMeshReporter:
    def test_export_json(self):
        report = GovernanceMeshReport(report_id="GM-TEST-001")
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = GovernanceMeshReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)

    def test_export_markdown(self):
        report = GovernanceMeshReport(
            report_id="GM-TEST-002",
            summary="All mesh checks passed.",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = GovernanceMeshReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Governance Mesh Report" in content
            assert "GM-TEST-002" in content

    def test_export_markdown_with_data(self):
        policy = DistributedPolicy(
            policy_id="POL-001",
            policy_type="schema",
            source_region="us-east-1",
            propagated_regions=["eu-west-1"],
        )
        validation = RegionalGovernanceValidation(
            validation_id="GV-001",
            policy_id="POL-001",
            region_id="us-east-1",
            compliance_status="compliant",
        )
        audit = CrossRegionComplianceAudit(
            audit_id="CA-001",
            compliance_pct=100.0,
            regions_audited=["us-east-1", "eu-west-1"],
            audit_scope=["POL-001"],
        )
        report = GovernanceMeshReport(
            report_id="GM-TEST-003",
            policies=[policy],
            validations=[validation],
            audits=[audit],
            summary="Test report with data",
            mesh_health="healthy",
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = GovernanceMeshReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "POL-001" in content
            assert "compliant" in content
            assert "100.0%" in content
