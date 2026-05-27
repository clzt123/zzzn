"""governance/mesh/reporter — JSON and Markdown report export"""

from __future__ import annotations

from pathlib import Path

from governance.mesh.schemas import GovernanceMeshReport


class GovernanceMeshReporter:
    """Exports governance mesh reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "governance/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: GovernanceMeshReport) -> str:
        """Export report as JSON. Returns the output file path."""
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: GovernanceMeshReport) -> str:
        """Export report as Markdown. Returns the output file path."""
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Governance Mesh Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Mesh Health:** {report.mesh_health.upper()}")
        lines.append("")

        # Policies
        if report.policies:
            lines.append("## Policies")
            for p in report.policies:
                lines.append(f"- **{p.policy_id}** ({p.policy_type}) v{p.version}: "
                             f"source={p.source_region}, "
                             f"propagated to {len(p.propagated_regions)} region(s)")
            lines.append("")

        # Validations
        if report.validations:
            lines.append("## Validations")
            for v in report.validations:
                lines.append(f"- **{v.validation_id}**: {v.policy_id} in {v.region_id} "
                             f"-> {v.compliance_status} ({len(v.violations)} violations)")
            lines.append("")

        # Audits
        if report.audits:
            lines.append("## Compliance Audits")
            for a in report.audits:
                lines.append(f"- **{a.audit_id}**: {a.compliance_pct:.1f}% compliant "
                             f"across {len(a.regions_audited)} region(s)")
            lines.append("")

        # Drifts
        if report.drifts:
            lines.append("## Policy Drifts")
            for d in report.drifts:
                lines.append(f"- **{d.drift_id}**: {d.policy_id} {d.region_a} vs {d.region_b} "
                             f"type={d.drift_type} score={d.divergence_score:.4f}")
            lines.append("")

        # Conflicts
        if report.conflicts:
            lines.append("## Governance Conflicts")
            for c in report.conflicts:
                lines.append(f"- **{c.conflict_id}**: {c.policy_id} "
                             f"severity={c.severity} status={c.resolution_status}")
            lines.append("")

        # Workflows
        if report.workflows:
            lines.append("## Approval Workflows")
            for w in report.workflows:
                lines.append(f"- **{w.workflow_id}**: {w.policy_id} "
                             f"{w.received_approvals}/{w.required_approvals} approvals "
                             f"({w.status})")
            lines.append("")

        # Manifests
        if report.manifests:
            lines.append("## Signed Manifests")
            for m in report.manifests:
                lines.append(f"- **{m.manifest_id}**: {m.region_id} signed by {m.signatory} "
                             f"with {len(m.policy_ids)} policy(s)")
            lines.append("")

        # Lineages
        if report.lineages:
            lines.append("## Policy Lineages")
            for le in report.lineages:
                lines.append(f"- **{le.entry_id}**: {le.policy_id} / {le.action} "
                             f"in {le.region}")
            lines.append("")

        # Summary
        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
