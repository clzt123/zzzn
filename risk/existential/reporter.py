"""risk/existential/reporter — JSON, Markdown, HTML, Grafana JSON export for existential risk reports"""

from __future__ import annotations

import json
from pathlib import Path

from risk.existential.schemas import ExistentialRiskReport


class ExistentialRiskReporter:
    """Exports existential risk reports in JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str = "operations/reports/existential") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: ExistentialRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: ExistentialRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Existential Risk Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Existential Risk:** {report.overall_existential_risk:.2f}/100")
        lines.append("")

        if report.instability:
            inst = report.instability
            lines.append("## Governance Instability")
            lines.append(f"- Instability Index: {inst.instability_index:.2f}")
            lines.append(f"- Cascade Risk: {inst.cascade_risk:.2f}")
            lines.append(f"- Sources: {', '.join(inst.instability_sources) if inst.instability_sources else 'none'}")
            lines.append(f"- Detected At: {inst.detected_at.isoformat()}")
            lines.append("")

        if report.extinction_forecast:
            ext = report.extinction_forecast
            lines.append("## Extinction Forecast")
            lines.append(f"- Extinction Probability: {ext.extinction_probability:.2f}%")
            lines.append(f"- Survival Probability: {ext.survival_probability:.2f}%")
            lines.append(f"- Time Horizon: {ext.time_horizon_years:.1f} years")
            lines.append(f"- Scenarios: {', '.join(ext.extinction_scenarios) if ext.extinction_scenarios else 'none'}")
            lines.append("")

        if report.collapse_prediction:
            clp = report.collapse_prediction
            lines.append("## Supra-Intelligence Collapse Prediction")
            lines.append(f"- Collapse Probability: {clp.collapse_probability:.2f}%")
            lines.append(f"- Timeline: {clp.collapse_timeline_months:.1f} months")
            lines.append(f"- Early Warning Signals: {clp.early_warning_signals}")
            lines.append(f"- Indicators: {', '.join(clp.collapse_indicators) if clp.collapse_indicators else 'none'}")
            lines.append("")

        if report.monoculture_risk:
            mon = report.monoculture_risk
            lines.append("## Ecosystem Monoculture Risk")
            lines.append(f"- Dominant Intelligence: {mon.dominant_intelligence_type}")
            lines.append(f"- Diversity Index: {mon.diversity_index:.4f}")
            lines.append(f"- Monoculture Vulnerability: {mon.monoculture_vulnerability:.2f}%")
            lines.append(f"- Mitigation Options: {', '.join(mon.mitigation_options) if mon.mitigation_options else 'none'}")
            lines.append("")

        if report.entropy_analysis:
            ent = report.entropy_analysis
            lines.append("## Constitutional Entropy Analysis")
            lines.append(f"- Entropy Rate: {ent.entropy_rate:.2f}")
            lines.append(f"- Entropy Acceleration: {ent.entropy_acceleration:.2f}")
            lines.append(f"- Irreversibility Threshold: {ent.irreversibility_threshold:.2f}")
            lines.append(f"- Sources: {', '.join(ent.entropy_sources) if ent.entropy_sources else 'none'}")
            lines.append("")

        if report.drift:
            drf = report.drift
            lines.append("## Irreversible Governance Drift")
            lines.append(f"- Drift Magnitude: {drf.drift_magnitude:.2f}")
            lines.append(f"- Recovery Possible: {drf.recovery_possible}")
            lines.append(f"- Drift Vectors: {', '.join(drf.drift_vector) if drf.drift_vector else 'none'}")
            lines.append(f"- Detected At: {drf.drift_detected_at.isoformat()}")
            lines.append("")

        if report.survivability_score:
            sur = report.survivability_score
            lines.append("## Civilization Survivability Score")
            lines.append(f"- Overall Survivability: {sur.overall_survivability:.2f}")
            lines.append(f"- Adaptive Capacity: {sur.adaptive_capacity:.2f}")
            lines.append(f"- Resource Resilience: {sur.resource_resilience:.2f}")
            lines.append(f"- Governance Adaptability: {sur.governance_adaptability:.2f}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: ExistentialRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"

        score_color = (
            "green" if report.overall_existential_risk <= 30
            else "orange" if report.overall_existential_risk <= 60
            else "red"
        )

        html_parts: list[str] = [
            "<!DOCTYPE html>",
            '<html lang="en">',
            "<head>",
            '<meta charset="UTF-8">',
            f"<title>Existential Risk Report — {report.report_id}</title>",
            "<style>",
            "body { font-family: 'Segoe UI', Arial, sans-serif; margin: 20px; background: #0a0a0f; color: #e0e0e0; }",
            "h1 { color: #ffffff; border-bottom: 2px solid #333; padding-bottom: 10px; }",
            "h2 { color: #aaa; margin-top: 30px; }",
            f".score {{ font-size: 48px; font-weight: bold; color: {score_color}; }}",
            ".panel { margin: 20px 0; padding: 15px; border: 1px solid #333; border-radius: 8px; background: #111118; }",
            "ul { padding-left: 20px; }",
            "li { margin: 4px 0; }",
            ".summary { font-style: italic; color: #ccc; }",
            "</style>",
            "</head>",
            "<body>",
            "<h1>Existential Risk Report</h1>",
            f'<div class="score">{report.overall_existential_risk:.2f} / 100</div>',
            f"<p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>",
        ]

        if report.instability:
            inst = report.instability
            html_parts.append('<div class="panel"><h2>Governance Instability</h2><ul>')
            html_parts.append(f"<li>Instability Index: {inst.instability_index:.2f}</li>")
            html_parts.append(f"<li>Cascade Risk: {inst.cascade_risk:.2f}</li>")
            html_parts.append(f"<li>Sources: {', '.join(inst.instability_sources) if inst.instability_sources else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.extinction_forecast:
            ext = report.extinction_forecast
            html_parts.append('<div class="panel"><h2>Extinction Forecast</h2><ul>')
            html_parts.append(f"<li>Extinction Probability: {ext.extinction_probability:.2f}%</li>")
            html_parts.append(f"<li>Survival Probability: {ext.survival_probability:.2f}%</li>")
            html_parts.append(f"<li>Time Horizon: {ext.time_horizon_years:.1f} years</li>")
            html_parts.append(f"<li>Scenarios: {', '.join(ext.extinction_scenarios) if ext.extinction_scenarios else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.collapse_prediction:
            clp = report.collapse_prediction
            html_parts.append('<div class="panel"><h2>Supra-Intelligence Collapse Prediction</h2><ul>')
            html_parts.append(f"<li>Collapse Probability: {clp.collapse_probability:.2f}%</li>")
            html_parts.append(f"<li>Timeline: {clp.collapse_timeline_months:.1f} months</li>")
            html_parts.append(f"<li>Early Warning Signals: {clp.early_warning_signals}</li>")
            html_parts.append(f"<li>Indicators: {', '.join(clp.collapse_indicators) if clp.collapse_indicators else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.monoculture_risk:
            mon = report.monoculture_risk
            html_parts.append('<div class="panel"><h2>Ecosystem Monoculture Risk</h2><ul>')
            html_parts.append(f"<li>Dominant Intelligence: {mon.dominant_intelligence_type}</li>")
            html_parts.append(f"<li>Diversity Index: {mon.diversity_index:.4f}</li>")
            html_parts.append(f"<li>Monoculture Vulnerability: {mon.monoculture_vulnerability:.2f}%</li>")
            html_parts.append(f"<li>Mitigation: {', '.join(mon.mitigation_options) if mon.mitigation_options else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.entropy_analysis:
            ent = report.entropy_analysis
            html_parts.append('<div class="panel"><h2>Constitutional Entropy Analysis</h2><ul>')
            html_parts.append(f"<li>Entropy Rate: {ent.entropy_rate:.2f}</li>")
            html_parts.append(f"<li>Entropy Acceleration: {ent.entropy_acceleration:.2f}</li>")
            html_parts.append(f"<li>Irreversibility Threshold: {ent.irreversibility_threshold:.2f}</li>")
            html_parts.append(f"<li>Sources: {', '.join(ent.entropy_sources) if ent.entropy_sources else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.drift:
            drf = report.drift
            html_parts.append('<div class="panel"><h2>Irreversible Governance Drift</h2><ul>')
            html_parts.append(f"<li>Drift Magnitude: {drf.drift_magnitude:.2f}</li>")
            html_parts.append(f"<li>Recovery Possible: {drf.recovery_possible}</li>")
            html_parts.append(f"<li>Vectors: {', '.join(drf.drift_vector) if drf.drift_vector else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.survivability_score:
            sur = report.survivability_score
            html_parts.append('<div class="panel"><h2>Civilization Survivability Score</h2><ul>')
            html_parts.append(f"<li>Overall Survivability: {sur.overall_survivability:.2f}</li>")
            html_parts.append(f"<li>Adaptive Capacity: {sur.adaptive_capacity:.2f}</li>")
            html_parts.append(f"<li>Resource Resilience: {sur.resource_resilience:.2f}</li>")
            html_parts.append(f"<li>Governance Adaptability: {sur.governance_adaptability:.2f}</li>")
            html_parts.append("</ul></div>")

        if report.summary:
            html_parts.append(f'<div class="panel summary"><h2>Summary</h2><p>{report.summary}</p></div>')

        html_parts.append("</body></html>")
        path.write_text("\n".join(html_parts), encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: ExistentialRiskReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"

        panels: list[dict] = []
        panels.append({
            "title": "Overall Existential Risk",
            "type": "gauge",
            "value": report.overall_existential_risk,
            "max": 100,
        })

        if report.instability:
            panels.append({
                "title": "Governance Instability Index",
                "type": "gauge",
                "value": report.instability.instability_index,
                "max": 100,
            })
            panels.append({
                "title": "Cascade Risk",
                "type": "gauge",
                "value": report.instability.cascade_risk,
                "max": 100,
            })

        if report.extinction_forecast:
            panels.append({
                "title": "Extinction Probability",
                "type": "gauge",
                "value": report.extinction_forecast.extinction_probability,
                "max": 100,
            })
            panels.append({
                "title": "Survival Probability",
                "type": "gauge",
                "value": report.extinction_forecast.survival_probability,
                "max": 100,
            })

        if report.collapse_prediction:
            panels.append({
                "title": "Collapse Probability",
                "type": "gauge",
                "value": report.collapse_prediction.collapse_probability,
                "max": 100,
            })

        if report.monoculture_risk:
            panels.append({
                "title": "Monoculture Vulnerability",
                "type": "gauge",
                "value": report.monoculture_risk.monoculture_vulnerability,
                "max": 100,
            })

        if report.entropy_analysis:
            panels.append({
                "title": "Entropy Rate",
                "type": "gauge",
                "value": report.entropy_analysis.entropy_rate,
                "max": 100,
            })

        if report.drift:
            panels.append({
                "title": "Governance Drift Magnitude",
                "type": "gauge",
                "value": report.drift.drift_magnitude,
                "max": 100,
            })

        if report.survivability_score:
            panels.append({
                "title": "Overall Survivability",
                "type": "gauge",
                "value": report.survivability_score.overall_survivability,
                "max": 100,
            })

        grafana_dashboard = {
            "dashboard": {
                "title": f"Existential Risk — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
