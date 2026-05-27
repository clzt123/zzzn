"""sovereign/governance/engine — singleton sovereign governance engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from sovereign.governance.schemas import (
    ComplianceMatrix,
    CrossBorderEnforcementRecord,
    GovernanceLineage,
    RegionalGovernancePartition,
    RegulatoryRiskAssessment,
    SignedGovernanceManifest,
    SovereignGovernanceReport,
    SovereignPolicyState,
)
from sovereign.governance.policy_orchestrator import SovereignPolicyOrchestrator
from sovereign.governance.compliance_intelligence import RegulatoryComplianceIntelligence
from sovereign.governance.sovereignty_validator import AISovereigntyValidator
from sovereign.governance.regional_partitioner import RegionalGovernancePartitioner
from sovereign.governance.cross_border_enforcer import CrossBorderPolicyEnforcer
from sovereign.governance.governance_ledger import ImmutableGovernanceLedger

PREFIX = "SVG"


class SovereignGovernanceEngine:
    """Singleton engine composing all sovereign governance analyzers into a unified report."""

    _instance: SovereignGovernanceEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.policy_orchestrator = SovereignPolicyOrchestrator()
        self.compliance_intel = RegulatoryComplianceIntelligence()
        self.sovereignty_validator = AISovereigntyValidator()
        self.regional_partitioner = RegionalGovernancePartitioner()
        self.cross_border_enforcer = CrossBorderPolicyEnforcer()
        self.governance_ledger = ImmutableGovernanceLedger()

    @classmethod
    def get_instance(cls) -> SovereignGovernanceEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> SovereignGovernanceReport:
        data = data or {}

        # Policy orchestration
        policy_states: list[SovereignPolicyState] = []
        pol_data = data.get("policy_data", {})
        if pol_data:
            pol_result = self.policy_orchestrator.orchestrate(pol_data)
            policy_states = self.policy_orchestrator.to_schemas(pol_result)

        # Compliance intelligence
        compliance_matrices: list[ComplianceMatrix] = []
        comp_data = data.get("compliance_data", {})
        if comp_data:
            comp_result = self.compliance_intel.analyze(comp_data)
            compliance_matrices.append(self.compliance_intel.to_schema(comp_result))

        # Sovereignty validation
        risk_assessments: list[RegulatoryRiskAssessment] = []
        sov_data = data.get("sovereignty_data", {})
        if sov_data:
            sov_result = self.sovereignty_validator.validate(sov_data)
            risk_assessments.append(self.sovereignty_validator.to_schema(sov_result))

        # Regional partitions
        partitions: list[RegionalGovernancePartition] = []
        part_data = data.get("partition_data", {})
        if part_data:
            part_result = self.regional_partitioner.partition(part_data)
            for p in part_result.get("partitions", []):
                partitions.append(RegionalGovernancePartition(
                    partition_id=f"SVG-RGP-{uuid.uuid4().hex[:8]}",
                    region_code=p.get("region_code", ""),
                    sovereign_policy_count=p.get("sovereign_policy_count", 0),
                    active_enforcement_rules=p.get("active_enforcement_rules", 0),
                    cross_border_agreements=p.get("cross_border_agreements", []),
                    data_sovereignty_pct=p.get("data_sovereignty_pct", 100.0),
                    partition_health=p.get("partition_health", "healthy"),
                ))

        # Cross-border enforcement
        cb_records: list[CrossBorderEnforcementRecord] = []
        cb_data = data.get("cross_border_data", {})
        if cb_data:
            cb_result = self.cross_border_enforcer.enforce(cb_data)
            for r in cb_result.get("enforcement_records", []):
                cb_records.append(CrossBorderEnforcementRecord(
                    enforcement_id=f"SVG-CBE-{uuid.uuid4().hex[:8]}",
                    source_region=r.get("source_region", ""),
                    target_region=r.get("target_region", ""),
                    policy_ref=r.get("policy_ref", ""),
                    enforcement_status=r.get("enforcement_status", "pending"),
                    signature_valid=r.get("signature_valid", False),
                ))

        # Governance ledger
        manifests: list[SignedGovernanceManifest] = []
        lineages: list[GovernanceLineage] = []
        ledger_data = data.get("ledger_data", {})
        if ledger_data:
            ledger_result = self.governance_ledger.record(ledger_data)
            manifests.append(self.governance_ledger.to_manifest(ledger_result))
            lineage_data = data.get("lineage_data", {})
            if lineage_data:
                lineage_result = self.governance_ledger.trace_lineage(lineage_data)
                lineages.append(self.governance_ledger.to_lineage(lineage_result))

        # Overall sovereignty score
        scores: list[float] = []
        if compliance_matrices:
            scores.append(compliance_matrices[0].compliance_score_pct)
        if risk_assessments:
            scores.append(risk_assessments[0].residual_risk_pct)
        if partitions:
            scores.append(100.0 - max(0, 100 - partitions[0].data_sovereignty_pct))
        overall = sum(scores) / len(scores) if scores else 100.0

        # Summary
        summary_parts: list[str] = []
        if policy_states:
            summary_parts.append(f"{len(policy_states)} policies orchestrated")
        if compliance_matrices:
            summary_parts.append(f"Compliance: {compliance_matrices[0].compliance_score_pct:.1f}%")
        if risk_assessments:
            summary_parts.append(f"Sovereignty risk: {risk_assessments[0].risk_category}")
        if partitions:
            summary_parts.append(f"{len(partitions)} regional partitions")
        if cb_records:
            summary_parts.append(f"{len(cb_records)} cross-border enforcements")
        if manifests:
            summary_parts.append(f"{len(manifests)} ledger entries")

        summary = "; ".join(summary_parts) if summary_parts else "No sovereign data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return SovereignGovernanceReport(
            report_id=report_id,
            policy_states=policy_states,
            compliance_matrices=compliance_matrices,
            governance_lineages=lineages,
            regulatory_risk_assessments=risk_assessments,
            regional_partitions=partitions,
            cross_border_records=cb_records,
            signed_manifests=manifests,
            overall_sovereignty_score=round(overall, 2),
            summary=summary,
        )
