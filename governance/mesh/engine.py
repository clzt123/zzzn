"""governance/mesh/engine — singleton governance mesh engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Literal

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


class GovernanceMeshEngine:
    """Singleton engine composing all governance mesh sub-systems."""

    _instance: GovernanceMeshEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.propagator = PolicyPropagator()
        self.validator = RegionalGovernanceValidator()
        self.auditor = CrossRegionComplianceAuditor()
        self.drift_detector = PolicyDriftDetector()
        self.conflict_resolver = GovernanceConflictResolver()
        self.approval_engine = FederatedApprovalEngine()
        self.manifest_signer = GovernanceManifestSigner()
        self.lineage_tracker = PolicyLineageTracker()

    @classmethod
    def get_instance(cls) -> GovernanceMeshEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def govern(self, data: dict | None = None) -> GovernanceMeshReport:
        """Run all governance mesh operations from input data.

        Processes policies, validations, audits, drifts, conflicts, workflows,
        manifests, and lineages from the input dict.
        """
        data = data or {}
        PREFIX = "GM"

        # --- Policies ---
        policies: list[DistributedPolicy] = []
        for p in data.get("policies", []):
            policy = self.propagator.propagate(
                policy_id=p.get("policy_id", f"POL-{len(policies)}"),
                source_region=p.get("source_region", "unknown"),
                target_regions=p.get("target_regions", []),
            )
            policies.append(policy)

        # --- Validations ---
        validations: list[RegionalGovernanceValidation] = []
        for v in data.get("validations", []):
            validation = self.validator.validate(
                region_id=v.get("region_id", ""),
                policy_id=v.get("policy_id", ""),
                compliance_data=v.get("compliance_data"),
            )
            validations.append(validation)

        # --- Audits ---
        audits: list[CrossRegionComplianceAudit] = []
        for a in data.get("audits", []):
            audit = self.auditor.audit(
                regions=a.get("regions", []),
                policies=a.get("policies", []),
            )
            audits.append(audit)

        # --- Drifts ---
        drifts: list[PolicyDriftDetection] = []
        for d in data.get("drifts", []):
            drift = self.drift_detector.detect(
                region_a=d.get("region_a", ""),
                region_b=d.get("region_b", ""),
                policy_id=d.get("policy_id", ""),
                versions_a=d.get("versions_a"),
                versions_b=d.get("versions_b"),
            )
            drifts.append(drift)

        # --- Conflicts ---
        conflicts: list[GovernanceConflict] = []
        for c in data.get("conflicts", []):
            conflict = self.conflict_resolver.detect_conflict(
                policy_id=c.get("policy_id", ""),
                regions=c.get("regions", []),
                policy_versions=c.get("policy_versions", {}),
            )
            if conflict:
                conflicts.append(conflict)

        # --- Workflows ---
        workflows: list[FederatedApprovalWorkflow] = []
        for w in data.get("workflows", []):
            workflow = self.approval_engine.create_workflow(
                policy_id=w.get("policy_id", ""),
                required_approvals=w.get("required_approvals", 1),
                approvers=w.get("approvers", []),
                deadline=w.get("deadline"),
            )
            # Process approvals and rejections
            for approver in w.get("approve_by", []):
                workflow = self.approval_engine.approve(workflow.workflow_id, approver)
            for rejecter in w.get("reject_by", []):
                workflow = self.approval_engine.reject(workflow.workflow_id, rejecter)
            workflows.append(workflow)

        # --- Manifests ---
        manifests: list[SignedGovernanceManifest] = []
        for m in data.get("manifests", []):
            manifest = self.manifest_signer.sign(
                region_id=m.get("region_id", ""),
                policy_ids=m.get("policy_ids", []),
                signatory=m.get("signatory", ""),
            )
            manifests.append(manifest)

        # --- Lineages ---
        lineages: list[PolicyLineageEntry] = []
        for le in data.get("lineages", []):
            entry = self.lineage_tracker.record(
                policy_id=le.get("policy_id", ""),
                action=le.get("action", "created"),
                region=le.get("region", ""),
                content_hash=le.get("content_hash", ""),
                previous_hash=le.get("previous_hash", ""),
            )
            lineages.append(entry)

        # --- Compute mesh health ---
        mesh_health = self._compute_health(policies, validations, audits, drifts, conflicts)

        # --- Build report ---
        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return GovernanceMeshReport(
            report_id=report_id,
            policies=policies,
            validations=validations,
            audits=audits,
            drifts=drifts,
            conflicts=conflicts,
            workflows=workflows,
            manifests=manifests,
            lineages=lineages,
            summary=f"Mesh Health: {mesh_health}. {len(policies)} policies, "
                    f"{len(validations)} validations, {len(audits)} audits, "
                    f"{len(drifts)} drifts, {len(conflicts)} conflicts.",
            mesh_health=mesh_health,
        )

    @staticmethod
    def _compute_health(
        policies: list[DistributedPolicy],
        validations: list[RegionalGovernanceValidation],
        audits: list[CrossRegionComplianceAudit],
        drifts: list[PolicyDriftDetection],
        conflicts: list[GovernanceConflict],
    ) -> str:
        """Compute overall mesh health from all components."""
        # Count active/critical issues
        active_conflicts = sum(1 for c in conflicts if c.resolution_status != "resolved")
        unresolved_drifts = sum(1 for d in drifts if not d.resolved)
        non_compliant = sum(
            1 for v in validations if v.compliance_status == "non_compliant"
        )
        low_compliance_audits = sum(1 for a in audits if a.compliance_pct < 50.0)

        if active_conflicts > 2 or low_compliance_audits > 0 or non_compliant > 3:
            return "critical"
        elif active_conflicts > 0 or unresolved_drifts > 0 or non_compliant > 0:
            return "degraded"
        elif policies:
            return "healthy"
        else:
            return "unknown"
