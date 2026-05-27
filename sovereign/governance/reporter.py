"""sovereign/governance/reporter — JSON, MD, HTML, Grafana JSON export for sovereign governance reports"""

from __future__ import annotations

import json
from pathlib import Path

from sovereign.governance.schemas import SovereignGovernanceReport


class SovereignGovernanceReporter:
    """Exports sovereign governance reports in JSON, MD, HTML, and Grafana JSON formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: SovereignGovernanceReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: SovereignGovernanceReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Sovereign Governance Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Sovereignty Score:** {report.overall_sovereignty_score:.1f}%")
        lines.append("")

        if report.policy_states:
            lines.append("## Sovereign Policy States")
            for ps in report.policy_states:
                lines.append(f"- **{ps.policy_name}**: {ps.enforcement_status} ({ps.jurisdiction}), propagated={ps.propagated_regions}")
            lines.append("")

        if report.compliance_matrices:
            lines.append("## Compliance Matrices")
            for cm in report.compliance_matrices:
                lines.append(f"- Compliance: {cm.compliance_score_pct:.1f}% | Violations: {cm.violation_count} | Remediation: {cm.remediation_required}")
            lines.append("")

        if report.regulatory_risk_assessments:
            lines.append("## Regulatory Risk Assessments")
            for ra in report.regulatory_risk_assessments:
                lines.append(f"- **{ra.risk_category}**: severity={ra.severity_score:.1f}, residual={ra.residual_risk_pct:.1f}%")
            lines.append("")

        if report.regional_partitions:
            lines.append("## Regional Governance Partitions")
            for rp in report.regional_partitions:
                lines.append(f"- {rp.region_code}: {rp.sovereign_policy_count} policies, health={rp.partition_health}, sovereignty={rp.data_sovereignty_pct:.1f}%")
            lines.append("")

        if report.cross_border_records:
            lines.append("## Cross-Border Enforcements")
            for cb in report.cross_border_records:
                lines.append(f"- {cb.source_region} → {cb.target_region}: {cb.enforcement_status} (sig valid: {cb.signature_valid})")
            lines.append("")

        if report.signed_manifests:
            lines.append("## Signed Governance Manifests")
            for sm in report.signed_manifests:
                lines.append(f"- `{sm.manifest_id}`: {sm.signatory_region}, algo={sm.signature_algorithm}, revoked={sm.revoked}")
            lines.append("")

        if report.governance_lineages:
            lines.append("## Governance Lineage")
            for gl in report.governance_lineages:
                lines.append(f"- {gl.source_policy_id}: depth={gl.propagation_depth}, regions={len(gl.propagated_to_regions)}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: SovereignGovernanceReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"
        score_color = "green" if report.overall_sovereignty_score >= 80 else "orange" if report.overall_sovereignty_score >= 50 else "red"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Sovereign Governance Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .score {{ font-size: 48px; font-weight: bold; color: {score_color}; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
    </style>
</head>
<body>
    <h1>Sovereign Governance Report</h1>
    <div class="score">{report.overall_sovereignty_score:.1f}%</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    <div class="panel"><h2>Summary</h2><p>{report.summary}</p></div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: SovereignGovernanceReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"

        panels: list[dict] = []
        panels.append({"title": "Sovereignty Score", "type": "gauge", "value": report.overall_sovereignty_score, "max": 100})

        if report.compliance_matrices:
            panels.append({"title": "Compliance Score", "type": "gauge", "value": report.compliance_matrices[0].compliance_score_pct, "max": 100})

        if report.regulatory_risk_assessments:
            panels.append({"title": "Regulatory Risk Severity", "type": "gauge", "value": report.regulatory_risk_assessments[0].severity_score, "max": 100})

        grafana_dashboard = {
            "dashboard": {
                "title": f"Sovereign Governance — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
