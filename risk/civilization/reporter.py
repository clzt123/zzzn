"""risk/civilization/reporter — JSON, MD, HTML, Grafana JSON export for civilization risk reports"""

from __future__ import annotations

import json
from pathlib import Path

from risk.civilization.schemas import CivilizationRiskReport


class CivilizationRiskReporter:
    """Exports civilization risk reports in JSON, Markdown, HTML, and Grafana JSON formats."""

    def __init__(self, output_dir: str = "operations/reports/civilization") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: CivilizationRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: CivilizationRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Civilization Risk Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Risk Score:** {report.overall_risk_score:.1f}/100")
        lines.append(f"**Civilization Resilience:** {report.civilization_resilience_score:.1f}/100")
        lines.append("")

        if report.collapse_predictions:
            lines.append("## Civilization Collapse Predictions")
            for c in report.collapse_predictions:
                lines.append(f"- Collapse Probability: {c.collapse_probability:.1f}%")
                lines.append(f"- Leading Indicators: {', '.join(c.leading_indicators) if c.leading_indicators else 'none'}")
                lines.append(f"- Cascade Triggers: {', '.join(c.cascade_triggers) if c.cascade_triggers else 'none'}")
                lines.append(f"- Timeline: {c.estimated_timeline_days} days")
                lines.append(f"- Mitigation Window Open: {c.mitigation_window_open}")
            lines.append("")

        if report.fragmentation_detections:
            lines.append("## Governance Fragmentation Detections")
            for f in report.fragmentation_detections:
                lines.append(f"- Fragmentation Index: {f.fragmentation_index:.1f}")
                lines.append(f"- Monitored Regions: {f.monitored_regions}")
                lines.append(f"- Conflicting Policies: {f.conflicting_policies}")
                lines.append(f"- Cohesion Score: {f.cohesion_score:.1f}")
                lines.append(f"- Trend: {f.fragmentation_trend}")
            lines.append("")

        if report.monoculture_detections:
            lines.append("## Intelligence Monoculture Detections")
            for m in report.monoculture_detections:
                lines.append(f"- Analyzed Models: {m.analyzed_models}")
                lines.append(f"- Diversity Deficit: {m.diversity_deficit_pct:.1f}%")
                lines.append(f"- Monoculture Risk: {m.monoculture_risk}")
                lines.append(f"- Affected Domains: {', '.join(m.affected_domains) if m.affected_domains else 'none'}")
            lines.append("")

        if report.instability_forecasts:
            lines.append("## Ecosystem Instability Forecasts")
            for inst in report.instability_forecasts:
                lines.append(f"- Ecosystem: {inst.ecosystem_ref}")
                lines.append(f"- Instability Probability: {inst.instability_probability:.1f}%")
                lines.append(f"- Vulnerable Components: {', '.join(inst.vulnerable_components) if inst.vulnerable_components else 'none'}")
                lines.append(f"- Horizon: {inst.forecast_horizon_days} days")
                lines.append(f"- Resilience Buffer: {inst.resilience_buffer_pct:.1f}%")
            lines.append("")

        if report.conflict_probabilities:
            lines.append("## Sovereign Conflict Probabilities")
            for sc in report.conflict_probabilities:
                lines.append(f"- Regions: {' vs '.join(sc.region_pair) if sc.region_pair else 'unspecified'}")
                lines.append(f"- Conflict Probability: {sc.conflict_probability:.1f}%")
                lines.append(f"- Disputed Issues: {', '.join(sc.disputed_issues) if sc.disputed_issues else 'none'}")
                lines.append(f"- Escalation Risk: {sc.escalation_risk}")
            lines.append("")

        if report.divergences:
            lines.append("## Regulatory Divergences")
            for d in report.divergences:
                lines.append(f"- {d.jurisdiction_a} vs {d.jurisdiction_b}: divergence={d.divergence_index:.1f}")
                lines.append(f"- Divergent Regulations: {len(d.divergent_regulations)}")
                lines.append(f"- Harmonization Feasibility: {d.harmonization_feasibility:.1f}%")
            lines.append("")

        if report.existential_risks:
            lines.append("## Existential Operational Risks")
            for e in report.existential_risks:
                lines.append(f"- Category: {e.risk_category}")
                lines.append(f"- Threat Score: {e.existential_threat_score:.1f}")
                lines.append(f"- Survival Probability: {e.survival_probability:.1f}%")
                lines.append(f"- Affected Layers: {', '.join(e.affected_civilization_layers) if e.affected_civilization_layers else 'none'}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: CivilizationRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"

        score_color = "green" if report.overall_risk_score <= 30 else "orange" if report.overall_risk_score <= 60 else "red"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Civilization Risk Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .score {{ font-size: 48px; font-weight: bold; color: {score_color}; }}
        .resilience {{ font-size: 24px; color: #555; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
        ul {{ padding-left: 20px; }}
    </style>
</head>
<body>
    <h1>Civilization Risk Report</h1>
    <div class="score">{report.overall_risk_score:.1f} / 100</div>
    <div class="resilience">Resilience: {report.civilization_resilience_score:.1f} / 100</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    <div class="panel"><h2>Summary</h2><p>{report.summary}</p></div>
    <div class="panel">
        <h2>Components</h2>
        <ul>
            <li>Collapse Predictions: {len(report.collapse_predictions)} entries</li>
            <li>Fragmentation Detections: {len(report.fragmentation_detections)} entries</li>
            <li>Monoculture Detections: {len(report.monoculture_detections)} entries</li>
            <li>Instability Forecasts: {len(report.instability_forecasts)} entries</li>
            <li>Conflict Probabilities: {len(report.conflict_probabilities)} entries</li>
            <li>Divergences: {len(report.divergences)} entries</li>
            <li>Existential Risks: {len(report.existential_risks)} entries</li>
        </ul>
    </div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: CivilizationRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"

        panels: list[dict] = []
        panels.append({"title": "Overall Risk Score", "type": "gauge", "value": report.overall_risk_score, "max": 100})
        panels.append({"title": "Civilization Resilience", "type": "gauge", "value": report.civilization_resilience_score, "max": 100})

        for c in report.collapse_predictions:
            panels.append({"title": f"Collapse Probability", "type": "gauge", "value": c.collapse_probability, "max": 100})

        for f in report.fragmentation_detections:
            panels.append({"title": "Governance Fragmentation", "type": "gauge", "value": f.fragmentation_index, "max": 100})

        for m in report.monoculture_detections:
            panels.append({"title": "Monoculture Diversity Deficit", "type": "gauge", "value": m.diversity_deficit_pct, "max": 100})

        for inst in report.instability_forecasts:
            panels.append({"title": f"Instability — {inst.ecosystem_ref}", "type": "gauge", "value": inst.instability_probability, "max": 100})

        for sc in report.conflict_probabilities:
            panels.append({"title": "Sovereign Conflict Probability", "type": "gauge", "value": sc.conflict_probability, "max": 100})

        for d in report.divergences:
            panels.append({"title": "Regulatory Divergence", "type": "gauge", "value": d.divergence_index, "max": 100})

        for e in report.existential_risks:
            panels.append({"title": f"Existential Threat — {e.risk_category}", "type": "gauge", "value": e.existential_threat_score, "max": 100})

        grafana_dashboard = {
            "dashboard": {
                "title": f"Civilization Risk — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
