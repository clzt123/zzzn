"""governance/audit/engine — singleton governance audit engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime
from pathlib import Path

from governance.audit.schemas import AuditReport, AuditRule, AuditSeverity
from governance.audit.schema_checker import SchemaViolationChecker
from governance.audit.cross_layer import CrossLayerImportDetector
from governance.audit.observability import ObservabilityGapDetector
from governance.audit.rollback_doc import RollbackDocChecker
from governance.audit.prompt_version import PromptVersionChecker
from governance.audit.untyped_payload import UntypedPayloadDetector
from governance.audit.policy_drift import PolicyDriftDetector


class GovernanceAuditEngine:
    """Singleton engine that orchestrates all governance audit checkers."""

    _instance: GovernanceAuditEngine | None = None
    _lock = threading.Lock()

    _DEFAULT_RULES: list[AuditRule] = [
        AuditRule(rule_id="GOV-001", name="Schema Version Check", description="All modules must have __version__", severity=AuditSeverity.HIGH, category="schema"),
        AuditRule(rule_id="GOV-002", name="Cross-Layer Import Check", description="Lower layers must not import from upper layers", severity=AuditSeverity.CRITICAL, category="architecture"),
        AuditRule(rule_id="GOV-003", name="Observability Check", description="Functions should have logging instrumentation", severity=AuditSeverity.LOW, category="observability"),
        AuditRule(rule_id="GOV-004", name="Rollback Documentation Check", description="Each module must have a rollback runbook", severity=AuditSeverity.HIGH, category="documentation"),
        AuditRule(rule_id="GOV-005", name="Prompt Version Check", description="All prompts must be versioned", severity=AuditSeverity.MEDIUM, category="prompts"),
        AuditRule(rule_id="GOV-006", name="Untyped Payload Check", description="Avoid dict payloads, use Pydantic models", severity=AuditSeverity.MEDIUM, category="typing"),
        AuditRule(rule_id="GOV-007", name="Policy Drift Check", description="Governance policies must match actual metrics", severity=AuditSeverity.HIGH, category="policy"),
    ]

    def __init__(self, project_root: str = ".", rules: list[AuditRule] | None = None) -> None:
        self.project_root = Path(project_root)
        self.rules = rules or self._DEFAULT_RULES
        self.schema_checker = SchemaViolationChecker()
        self.cross_layer_detector = CrossLayerImportDetector()
        self.observability_detector = ObservabilityGapDetector()
        self.rollback_checker = RollbackDocChecker()
        self.prompt_checker = PromptVersionChecker()
        self.untyped_detector = UntypedPayloadDetector()
        self.policy_drift_detector = PolicyDriftDetector()

    @classmethod
    def get_instance(cls, project_root: str = ".") -> GovernanceAuditEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls(project_root=project_root)
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def run(self, source_dirs: list[str] | None = None) -> AuditReport:
        if source_dirs is None:
            source_dirs = [
                "common", "domain", "services", "tools", "orchestrators",
                "api", "worker", "apps",
                "evaluation", "operations", "governance", "chaos", "executive",
            ]

        root = self.project_root
        report_id = f"AUDIT-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        report = AuditReport(
            report_id=report_id,
            rules_checked=[r.rule_id for r in self.rules],
        )

        # Run schema checks
        for src_dir in source_dirs:
            dir_path = root / src_dir
            if dir_path.exists():
                report.schema_violations.extend(
                    self.schema_checker.check_directory(str(dir_path))
                )

        # Run cross-layer checks
        for src_dir in source_dirs:
            dir_path = root / src_dir
            if dir_path.exists():
                report.cross_layer_violations.extend(
                    self.cross_layer_detector.check_directory(str(dir_path))
                )

        # Run observability checks
        for src_dir in source_dirs:
            dir_path = root / src_dir
            if dir_path.exists():
                report.observability_gaps.extend(
                    self.observability_detector.check_directory(str(dir_path))
                )

        # Run rollback doc check
        report.missing_rollback_docs = self.rollback_checker.check(str(root))

        # Run prompt version check
        report.unversioned_prompts = self.prompt_checker.check(str(root))

        # Run untyped payload check
        for src_dir in source_dirs:
            dir_path = root / src_dir
            if dir_path.exists():
                report.untyped_payloads.extend(
                    self.untyped_detector.check_directory(str(dir_path))
                )

        # Compute totals
        report.total_violations = (
            len(report.schema_violations)
            + len(report.cross_layer_violations)
            + len(report.observability_gaps)
            + len(report.missing_rollback_docs)
            + len(report.unversioned_prompts)
            + len(report.untyped_payloads)
            + len(report.policy_drifts)
        )

        # Determine passed/failed rules
        violation_types: dict[str, bool] = {
            "GOV-001": any(v.severity == AuditSeverity.HIGH for v in report.schema_violations),
            "GOV-002": len(report.cross_layer_violations) > 0,
            "GOV-003": len(report.observability_gaps) > 0,
            "GOV-004": len(report.missing_rollback_docs) > 0,
            "GOV-005": len(report.unversioned_prompts) > 0,
            "GOV-006": len(report.untyped_payloads) > 0,
            "GOV-007": len(report.policy_drifts) > 0,
        }

        for rule in self.rules:
            if violation_types.get(rule.rule_id, False):
                report.failed_rules.append(rule.rule_id)
            else:
                report.passed_rules.append(rule.rule_id)

        return report
