from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Optional

from .schemas import (
    AdaptivePromptLineage,
    BoundedLearningControl,
    LearningApprovalWorkflow,
    PolicyEvolutionGovernance,
    ProductionSandboxReport,
    ReplayVerification,
    RollbackVerification,
    TenantIsolationEnforcement,
)


class ProductionSandboxReporter:
    """Exports production sandbox reports in JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str | None = None) -> None:
        self.output_dir = output_dir or "."
        os.makedirs(self.output_dir, exist_ok=True)

    def export_json(self, report: ProductionSandboxReport) -> str:
        filepath = os.path.join(self.output_dir, f"{report.report_id}.json")
        data = report.model_dump(mode="json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return filepath

    def export_markdown(self, report: ProductionSandboxReport) -> str:
        filepath = os.path.join(self.output_dir, f"{report.report_id}.md")
        lines: list[str] = []
        lines.append("# ProductionSandbox Simulation Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated At:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Sandbox Score:** {report.overall_sandbox_score:.4f}")
        lines.append("")
        if report.summary:
            lines.append(f"**Summary:** {report.summary}")
            lines.append("")

        lines.append("## Details")
        lines.append("")

        # Learning Approval Workflow
        if report.learning_approval_workflow is not None:
            a = report.learning_approval_workflow
            lines.append("### Learning Approval Workflow")
            lines.append(f"- Approval ID: {a.approval_id}")
            lines.append(f"- Pending Approvals: {a.pending_approvals}")
            lines.append(f"- Approved Count: {a.approved_count}")
            lines.append(f"- Approval Rate: {a.approval_rate:.4f}")
            lines.append(f"- Approval States: {', '.join(a.approval_states)}")
            lines.append("")

        # Policy Evolution Governance
        if report.policy_evolution_governance is not None:
            p = report.policy_evolution_governance
            lines.append("### Policy Evolution Governance")
            lines.append(f"- Governance ID: {p.governance_id}")
            lines.append(f"- Version Count: {p.version_count}")
            lines.append(f"- Evolution Fitness: {p.evolution_fitness:.4f}")
            lines.append(f"- Governance Approved: {p.governance_approved}")
            lines.append("")

        # Adaptive Prompt Lineage
        if report.adaptive_prompt_lineage is not None:
            l = report.adaptive_prompt_lineage
            lines.append("### Adaptive Prompt Lineage")
            lines.append(f"- Lineage ID: {l.lineage_id}")
            lines.append(f"- Lineage Depth: {l.lineage_depth}")
            lines.append(f"- Lineage Verified: {l.lineage_verified}")
            lines.append(f"- Prompt Versions: {', '.join(l.prompt_versions)}")
            lines.append("")

        # Replay Verification
        if report.replay_verification is not None:
            r = report.replay_verification
            lines.append("### Replay Verification")
            lines.append(f"- Verification ID: {r.verification_id}")
            lines.append(f"- Replay Attempts: {r.replay_attempts}")
            lines.append(f"- Replay Success Rate: {(r.replay_success_rate if r else 0.0):.4f}")
            lines.append(f"- Deterministic Verified: {r.deterministic_verified}")
            lines.append("")

        # Rollback Verification
        if report.rollback_verification is not None:
            rb = report.rollback_verification
            lines.append("### Rollback Verification")
            lines.append(f"- Verification ID: {rb.verification_id}")
            lines.append(f"- Rollback Attempts: {rb.rollback_attempts}")
            lines.append(f"- Rollback Success Rate: {(rb.rollback_success_rate if rb else 0.0):.4f}")
            lines.append(f"- Rollback Safe: {rb.rollback_safe}")
            lines.append("")

        # Tenant Isolation Enforcement
        if report.tenant_isolation_enforcement is not None:
            t = report.tenant_isolation_enforcement
            lines.append("### Tenant Isolation Enforcement")
            lines.append(f"- Enforcement ID: {t.enforcement_id}")
            lines.append(f"- Tenant IDs: {', '.join(t.tenant_ids)}")
            lines.append(f"- Isolation Verified: {t.isolation_verified}")
            lines.append(f"- Cross-Tenant Leaks: {t.cross_tenant_leaks}")
            lines.append(f"- Enforcement Level: {t.enforcement_level}")
            lines.append("")

        # Bounded Learning Control
        if report.bounded_learning_control is not None:
            b = report.bounded_learning_control
            lines.append("### Bounded Learning Control")
            lines.append(f"- Control ID: {b.control_id}")
            lines.append(f"- Autonomy Level: {b.autonomy_level}")
            lines.append(f"- Bound Violations: {b.bound_violations}")
            lines.append(f"- Is Bounded: {b.is_bounded}")
            lines.append(f"- Learning Bounds: {', '.join(b.learning_bounds)}")
            lines.append("")

        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def _build_score_table(self, report: ProductionSandboxReport) -> str:
        rows: list[str] = []
        rows.append("<table>")
        rows.append("<tr><th>Metric</th><th>Value</th></tr>")
        rows.append(f"<tr><td>Report ID</td><td>{report.report_id}</td></tr>")
        rows.append(f"<tr><td>Overall Sandbox Score</td><td>{report.overall_sandbox_score:.4f}</td></tr>")

        if report.learning_approval_workflow is not None:
            a = report.learning_approval_workflow
            rows.append(f"<tr><td>Approval Rate</td><td>{a.approval_rate:.4f}</td></tr>")

        if report.policy_evolution_governance is not None:
            p = report.policy_evolution_governance
            rows.append(f"<tr><td>Evolution Fitness</td><td>{p.evolution_fitness:.4f}</td></tr>")

        if report.replay_verification is not None:
            r = report.replay_verification
            rows.append(f"<tr><td>Replay Success Rate</td><td>{(r.replay_success_rate if r else 0.0):.4f}</td></tr>")

        if report.rollback_verification is not None:
            rb = report.rollback_verification
            rows.append(f"<tr><td>Rollback Success Rate</td><td>{(rb.rollback_success_rate if rb else 0.0):.4f}</td></tr>")

        rows.append("</table>")
        return "\n".join(rows)

    def export_html(self, report: ProductionSandboxReport) -> str:
        filepath = os.path.join(self.output_dir, f"{report.report_id}.html")

        score_table = self._build_score_table(report)

        html_parts: list[str] = []
        html_parts.append("<html><head>")
        html_parts.append("<meta charset='utf-8'>")
        html_parts.append("<title>ProductionSandbox Simulation Report</title>")
        html_parts.append("<style>")
        html_parts.append("body { font-family: Arial, sans-serif; margin: 20px; }")
        html_parts.append("table { border-collapse: collapse; width: 100%; margin: 20px 0; }")
        html_parts.append("th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }")
        html_parts.append("th { background-color: #4CAF50; color: white; }")
        html_parts.append("tr:nth-child(even) { background-color: #f2f2f2; }")
        html_parts.append("</style>")
        html_parts.append("</head><body>")
        html_parts.append("<h1>ProductionSandbox Simulation Report</h1>")
        html_parts.append(score_table)

        html_parts.append("<h2>Details</h2>")

        if report.learning_approval_workflow is not None:
            html_parts.append("<h3>Learning Approval Workflow</h3>")

        if report.policy_evolution_governance is not None:
            html_parts.append("<h3>Policy Evolution Governance</h3>")

        if report.adaptive_prompt_lineage is not None:
            html_parts.append("<h3>Adaptive Prompt Lineage</h3>")

        if report.replay_verification is not None:
            html_parts.append("<h3>Replay Verification</h3>")

        if report.rollback_verification is not None:
            html_parts.append("<h3>Rollback Verification</h3>")

        if report.tenant_isolation_enforcement is not None:
            html_parts.append("<h3>Tenant Isolation Enforcement</h3>")

        if report.bounded_learning_control is not None:
            html_parts.append("<h3>Bounded Learning Control</h3>")

        html_parts.append(f"<p><strong>Summary:</strong> {report.summary}</p>")
        html_parts.append("</body></html>")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(html_parts))
        return filepath
