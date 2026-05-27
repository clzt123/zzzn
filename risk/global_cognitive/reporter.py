"""risk/global_cognitive/reporter — JSON, MD, HTML, Grafana JSON export for global cognitive risk reports"""

from __future__ import annotations

import json
from pathlib import Path

from risk.global_cognitive.schemas import GlobalCognitiveRiskReport


class GlobalCognitiveRiskReporter:
    """Exports global cognitive risk reports in JSON, MD, HTML, and Grafana JSON formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: GlobalCognitiveRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: GlobalCognitiveRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Global Cognitive Risk Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Risk Score:** {report.overall_risk_score:.1f}/100")
        lines.append("")

        if report.operational_risk_data:
            lines.append("## Worldwide Operational Risk")
            for o in report.operational_risk_data:
                lines.append(f"- Sovereign Risk Index: {o.sovereign_risk_index:.1f}")
                lines.append(f"- Affected Regions: {', '.join(o.affected_regions) if o.affected_regions else 'none'}")
                lines.append(f"- Total Exposure: ${o.total_exposure_millions:.1f}M")
            lines.append("")

        if report.instability_data:
            lines.append("## Sovereign Instability Forecasts")
            for f in report.instability_data:
                lines.append(f"- **{f.sovereign_region}**: instability={f.instability_score:.1f}, factors={len(f.contributing_factors)}")
            lines.append("")

        if report.regulatory_drift_data:
            lines.append("## Regulatory Drift Predictions")
            for r in report.regulatory_drift_data:
                lines.append(f"- **{r.jurisdiction}**: {r.drift_direction}, gap={r.regulatory_gap_pct:.1f}%")
            lines.append("")

        if report.governance_collapse_data:
            lines.append("## AI Governance Collapse Detection")
            for g in report.governance_collapse_data:
                lines.append(f"- Stability Score: {g.governance_stability_score:.1f}")
                lines.append(f"- TTC: {g.time_to_collapse_days:.1f} days")
                lines.append(f"- At-Risk Frameworks: {', '.join(g.at_risk_frameworks) if g.at_risk_frameworks else 'none'}")
            lines.append("")

        if report.systemic_risk_data:
            lines.append("## Enterprise Systemic Risk")
            for s in report.systemic_risk_data:
                lines.append(f"- Failure Probability: {s.systemic_failure_probability:.1f}%")
                lines.append(f"- Critical Nodes: {len(s.critical_nodes)}")
                lines.append(f"- Contagion Vectors: {s.contagion_vector_count}")
            lines.append("")

        if report.geopolitical_data:
            lines.append("## Geopolitical Dependency Models")
            for g in report.geopolitical_data:
                lines.append(f"- **{g.source_region}**: exposure={g.risk_exposure_score:.1f}, diversification={g.diversification_index:.1f}")
            lines.append("")

        if report.mitigation_data:
            lines.append("## Mitigation Strategy Graphs")
            for m in report.mitigation_data:
                lines.append(f"- Nodes: {len(m.nodes)}, Edges: {len(m.edges)}")
                lines.append(f"- Coverage: {m.coverage_pct:.1f}%")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: GlobalCognitiveRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"

        score_color = "green" if report.overall_risk_score <= 30 else "orange" if report.overall_risk_score <= 60 else "red"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Global Cognitive Risk Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .score {{ font-size: 48px; font-weight: bold; color: {score_color}; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
        ul {{ padding-left: 20px; }}
    </style>
</head>
<body>
    <h1>Global Cognitive Risk Report</h1>
    <div class="score">{report.overall_risk_score:.1f} / 100</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    <div class="panel"><h2>Summary</h2><p>{report.summary}</p></div>
    <div class="panel">
        <h2>Components</h2>
        <ul>
            <li>Operational Risk Data: {len(report.operational_risk_data)} entries</li>
            <li>Instability Data: {len(report.instability_data)} entries</li>
            <li>Regulatory Drift Data: {len(report.regulatory_drift_data)} entries</li>
            <li>Governance Collapse Data: {len(report.governance_collapse_data)} entries</li>
            <li>Systemic Risk Data: {len(report.systemic_risk_data)} entries</li>
            <li>Geopolitical Data: {len(report.geopolitical_data)} entries</li>
            <li>Mitigation Data: {len(report.mitigation_data)} entries</li>
        </ul>
    </div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: GlobalCognitiveRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"

        panels: list[dict] = []
        panels.append({"title": "Overall Risk Score", "type": "gauge", "value": report.overall_risk_score, "max": 100})

        for o in report.operational_risk_data:
            panels.append({"title": f"Operational Risk — Sovereign Index", "type": "gauge", "value": o.sovereign_risk_index, "max": 100})

        for f in report.instability_data:
            panels.append({"title": f"Instability — {f.sovereign_region}", "type": "gauge", "value": f.instability_score, "max": 100})

        for g in report.governance_collapse_data:
            panels.append({"title": "Governance Stability", "type": "gauge", "value": g.governance_stability_score, "max": 100})

        for s in report.systemic_risk_data:
            panels.append({"title": "Systemic Failure Probability", "type": "gauge", "value": s.systemic_failure_probability, "max": 100})

        for geo in report.geopolitical_data:
            panels.append({"title": f"Geopolitical Exposure — {geo.source_region}", "type": "gauge", "value": geo.risk_exposure_score, "max": 100})

        grafana_dashboard = {
            "dashboard": {
                "title": f"Global Cognitive Risk — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
