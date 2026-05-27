"""risk/predictive/reporter — JSON, MD, Grafana JSON export for predictive risk reports"""

from __future__ import annotations

import json
from pathlib import Path

from risk.predictive.schemas import EnterpriseRiskReport


class PredictiveRiskReporter:
    """Exports predictive risk reports in JSON, Markdown, and Grafana JSON formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: EnterpriseRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: EnterpriseRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Predictive Risk Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Risk Score:** {report.overall_risk_score:.1f}/100")
        lines.append("")

        if report.cascading_risks:
            lines.append("## Cascading Risks")
            for c in report.cascading_risks:
                lines.append(f"- **{c.source_domain}**: probability={c.probability_of_cascade:.1f}%, blast={c.estimated_blast_radius}")
            lines.append("")

        if report.instability_forecasts:
            lines.append("## Regional Instability")
            for f in report.instability_forecasts:
                lines.append(f"- **{f.region_id}**: score={f.instability_score:.1f}, factors={len(f.contributing_factors)}")
            lines.append("")

        if report.vendor_risks:
            lines.append("## Vendor Dependency Risks")
            for v in report.vendor_risks:
                lines.append(f"- **{v.vendor_name}**: score={v.risk_score:.1f}, SPOF={v.single_point_of_failure}")
            lines.append("")

        if report.governance_drifts:
            lines.append("## Governance Drifts")
            for g in report.governance_drifts:
                lines.append(f"- **{g.policy_area}**: {g.drift_direction}, gap={g.compliance_gap_pct:.1f}%")
            lines.append("")

        if report.collapse_predictions:
            lines.append("## Collapse Predictions")
            for c in report.collapse_predictions:
                lines.append(f"- **{c.system_component}**: probability={c.collapse_probability:.1f}%, TTC={c.time_to_collapse_hours:.1f}h")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: EnterpriseRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"

        panels: list[dict] = []
        panels.append({"title": "Overall Risk Score", "type": "gauge", "value": report.overall_risk_score, "max": 100})

        for c in report.cascading_risks:
            panels.append({"title": f"Cascade Risk — {c.source_domain}", "type": "gauge", "value": c.probability_of_cascade, "max": 100})

        for v in report.vendor_risks:
            panels.append({"title": f"Vendor Risk — {v.vendor_name}", "type": "gauge", "value": v.risk_score, "max": 100})

        for c in report.collapse_predictions:
            panels.append({"title": f"Collapse — {c.system_component}", "type": "gauge", "value": c.collapse_probability, "max": 100})

        grafana_dashboard = {
            "dashboard": {
                "title": f"Predictive Risk — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
