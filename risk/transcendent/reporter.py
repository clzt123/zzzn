"""risk/transcendent/reporter — JSON, Markdown, and HTML export for transcendent risk reports"""

from __future__ import annotations

import json
from pathlib import Path

from risk.transcendent.schemas import TranscendentRiskReport


class TranscendentRiskReporter:
    """Exports transcendent risk reports in JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str | None = None) -> None:
        self.output_dir = Path(output_dir) if output_dir is not None else Path("operations/reports/transcendent")

    def export_json(self, report: TranscendentRiskReport, filename: str | None = None) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / (filename if filename else f"{report.report_id}.json")
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: TranscendentRiskReport, filename: str | None = None) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / (filename if filename else f"{report.report_id}.md")

        lines: list[str] = []
        lines.append(f"# Transcendent Risk Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Transcendent Risk:** {report.overall_transcendent_risk:.2f}/100")
        lines.append("")

        if report.collapse_prediction:
            clp = report.collapse_prediction
            lines.append("## Transcendent Collapse Prediction")
            lines.append(f"- Collapse Probability: {clp.collapse_probability:.2f}%")
            lines.append(f"- Collapse Horizon: {clp.collapse_horizon_years:.1f} years")
            lines.append(f"- Early Warning Count: {clp.early_warning_count}")
            lines.append(f"- Indicators: {', '.join(clp.collapse_indicators) if clp.collapse_indicators else 'none'}")
            lines.append("")

        if report.governance_entropy:
            ent = report.governance_entropy
            lines.append("## Irreversible Governance Entropy")
            lines.append(f"- Entropy Accumulation Rate: {ent.entropy_accumulation_rate:.2f}")
            lines.append(f"- Irreversibility Ratio: {ent.irreversibility_ratio:.4f}")
            lines.append(f"- Detected At: {ent.entropy_detected_at.isoformat()}")
            lines.append(f"- Sources: {', '.join(ent.entropy_sources) if ent.entropy_sources else 'none'}")
            lines.append("")

        if report.instability_forecast:
            ins = report.instability_forecast
            lines.append("## Meta-Ecosystem Instability Forecast")
            lines.append(f"- Instability Index: {ins.instability_index:.2f}")
            lines.append(f"- Forecast Horizon: {ins.forecast_horizon_months:.1f} months")
            lines.append(f"- Stability Margin: {ins.stability_margin:.2f}")
            lines.append(f"- Drivers: {', '.join(ins.instability_drivers) if ins.instability_drivers else 'none'}")
            lines.append("")

        if report.fragmentation:
            frg = report.fragmentation
            lines.append("## Supra-Intelligence Fragmentation")
            lines.append(f"- Fragmentation Severity: {frg.fragmentation_severity:.2f}")
            lines.append(f"- Reintegration Possible: {frg.reintegration_possible}")
            lines.append(f"- Signature: {frg.fragmentation_signature}")
            lines.append(f"- Domains: {', '.join(frg.fragmented_domains) if frg.fragmented_domains else 'none'}")
            lines.append("")

        if report.extinction_risk:
            ext = report.extinction_risk
            lines.append("## Constitutional Extinction Risk")
            lines.append(f"- Extinction Probability: {ext.extinction_probability:.2f}%")
            lines.append(f"- Survival Horizon: {ext.survival_horizon_years:.1f} years")
            lines.append(f"- Mitigation Effectiveness: {ext.mitigation_effectiveness:.2f}")
            lines.append(f"- Scenarios: {', '.join(ext.extinction_scenarios) if ext.extinction_scenarios else 'none'}")
            lines.append("")

        if report.continuity_score:
            cnt = report.continuity_score
            lines.append("## Existential Continuity Score")
            lines.append(f"- Overall Existential Score: {cnt.overall_existential_score:.2f}")
            lines.append(f"- Resilience Capacity: {cnt.resilience_capacity:.2f}")
            lines.append(f"- Adaptation Potential: {cnt.adaptation_potential:.2f}")
            lines.append(f"- Governance Endurance: {cnt.governance_endurance:.2f}")
            lines.append("")

        if report.survivability_forecast:
            sur = report.survivability_forecast
            lines.append("## Civilization Survivability Forecast")
            lines.append(f"- Survivability Index: {sur.survivability_index:.2f}")
            lines.append(f"- Long-Term Trajectory: {sur.long_term_trajectory}")
            lines.append(f"- Forecast Confidence: {sur.forecast_confidence:.2f}")
            lines.append(f"- Factors: {', '.join(sur.survivability_factors) if sur.survivability_factors else 'none'}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: TranscendentRiskReport, filename: str | None = None) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / (filename if filename else f"{report.report_id}.html")

        score = report.overall_transcendent_risk
        score_color = (
            "green" if score <= 30
            else "orange" if score <= 60
            else "red"
        )

        html_parts: list[str] = [
            "<!DOCTYPE html>",
            '<html lang="en">',
            "<head>",
            '<meta charset="UTF-8">',
            f"<title>Transcendent Risk Report — {report.report_id}</title>",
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
            "<h1>Transcendent Risk Report</h1>",
            f'<div class="score">{(report.overall_transcendent_risk if report else 0.0):.2f} / 100</div>',
            f"<p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>",
        ]

        if report.collapse_prediction:
            clp = report.collapse_prediction
            html_parts.append('<div class="panel"><h2>Transcendent Collapse Prediction</h2><ul>')
            html_parts.append(f"<li>Collapse Probability: {(clp.collapse_probability if clp else 0.0):.2f}%</li>")
            html_parts.append(f"<li>Collapse Horizon: {(clp.collapse_horizon_years if clp else 0.0):.1f} years</li>")
            html_parts.append(f"<li>Early Warning Count: {clp.early_warning_count}</li>")
            html_parts.append(f"<li>Indicators: {', '.join(clp.collapse_indicators) if clp.collapse_indicators else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.governance_entropy:
            ent = report.governance_entropy
            html_parts.append('<div class="panel"><h2>Irreversible Governance Entropy</h2><ul>')
            html_parts.append(f"<li>Entropy Accumulation Rate: {(ent.entropy_accumulation_rate if ent else 0.0):.2f}</li>")
            html_parts.append(f"<li>Irreversibility Ratio: {(ent.irreversibility_ratio if ent else 0.0):.4f}</li>")
            html_parts.append(f"<li>Detected At: {ent.entropy_detected_at.isoformat()}</li>")
            html_parts.append(f"<li>Sources: {', '.join(ent.entropy_sources) if ent.entropy_sources else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.instability_forecast:
            ins = report.instability_forecast
            html_parts.append('<div class="panel"><h2>Meta-Ecosystem Instability Forecast</h2><ul>')
            html_parts.append(f"<li>Instability Index: {(ins.instability_index if ins else 0.0):.2f}</li>")
            html_parts.append(f"<li>Forecast Horizon: {(ins.forecast_horizon_months if ins else 0.0):.1f} months</li>")
            html_parts.append(f"<li>Stability Margin: {(ins.stability_margin if ins else 0.0):.2f}</li>")
            html_parts.append(f"<li>Drivers: {', '.join(ins.instability_drivers) if ins.instability_drivers else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.fragmentation:
            frg = report.fragmentation
            html_parts.append('<div class="panel"><h2>Supra-Intelligence Fragmentation</h2><ul>')
            html_parts.append(f"<li>Fragmentation Severity: {(frg.fragmentation_severity if frg else 0.0):.2f}</li>")
            html_parts.append(f"<li>Reintegration Possible: {frg.reintegration_possible}</li>")
            html_parts.append(f"<li>Signature: {frg.fragmentation_signature}</li>")
            html_parts.append(f"<li>Domains: {', '.join(frg.fragmented_domains) if frg.fragmented_domains else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.extinction_risk:
            ext = report.extinction_risk
            html_parts.append('<div class="panel"><h2>Constitutional Extinction Risk</h2><ul>')
            html_parts.append(f"<li>Extinction Probability: {(ext.extinction_probability if ext else 0.0):.2f}%</li>")
            html_parts.append(f"<li>Survival Horizon: {(ext.survival_horizon_years if ext else 0.0):.1f} years</li>")
            html_parts.append(f"<li>Mitigation Effectiveness: {(ext.mitigation_effectiveness if ext else 0.0):.2f}</li>")
            html_parts.append(f"<li>Scenarios: {', '.join(ext.extinction_scenarios) if ext.extinction_scenarios else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.continuity_score:
            cnt = report.continuity_score
            html_parts.append('<div class="panel"><h2>Existential Continuity Score</h2><ul>')
            html_parts.append(f"<li>Overall Existential Score: {(cnt.overall_existential_score if cnt else 0.0):.2f}</li>")
            html_parts.append(f"<li>Resilience Capacity: {(cnt.resilience_capacity if cnt else 0.0):.2f}</li>")
            html_parts.append(f"<li>Adaptation Potential: {(cnt.adaptation_potential if cnt else 0.0):.2f}</li>")
            html_parts.append(f"<li>Governance Endurance: {(cnt.governance_endurance if cnt else 0.0):.2f}</li>")
            html_parts.append("</ul></div>")

        if report.survivability_forecast:
            sur = report.survivability_forecast
            html_parts.append('<div class="panel"><h2>Civilization Survivability Forecast</h2><ul>')
            html_parts.append(f"<li>Survivability Index: {(sur.survivability_index if sur else 0.0):.2f}</li>")
            html_parts.append(f"<li>Long-Term Trajectory: {sur.long_term_trajectory}</li>")
            html_parts.append(f"<li>Forecast Confidence: {(sur.forecast_confidence if sur else 0.0):.2f}</li>")
            html_parts.append(f"<li>Factors: {', '.join(sur.survivability_factors) if sur.survivability_factors else 'none'}</li>")
            html_parts.append("</ul></div>")

        if report.summary:
            html_parts.append(f'<div class="panel summary"><h2>Summary</h2><p>{report.summary}</p></div>')

        html_parts.append("</body></html>")
        path.write_text("\n".join(html_parts), encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: TranscendentRiskReport, filename: str | None = None) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / (filename if filename else f"{report.report_id}-grafana.json")

        panels: list[dict[str, object]] = []
        panels.append({"title": "Overall Transcendent Risk", "type": "gauge", "value": report.overall_transcendent_risk, "max": 100})

        if report.collapse_prediction is not None:
            clp = report.collapse_prediction
            panels.append(
                {
                    "title": "Collapse Prediction",
                    "type": "gauge",
                    "value": (clp.collapse_probability if clp else 0.0),
                    "max": 100,
                    "fields": {
                        "horizon_years": (clp.collapse_horizon_years if clp else 0.0),
                        "early_warnings": (clp.early_warning_count if clp else 0),
                    },
                }
            )

        if report.governance_entropy is not None:
            ent = report.governance_entropy
            panels.append(
                {
                    "title": "Governance Entropy",
                    "type": "gauge",
                    "value": (ent.entropy_accumulation_rate if ent else 0.0),
                    "max": 100,
                    "fields": {
                        "irreversibility_ratio": (ent.irreversibility_ratio if ent else 0.0),
                    },
                }
            )

        if report.instability_forecast is not None:
            ins = report.instability_forecast
            panels.append(
                {
                    "title": "Instability Forecast",
                    "type": "gauge",
                    "value": (ins.instability_index if ins else 0.0),
                    "max": 100,
                    "fields": {
                        "stability_margin": (ins.stability_margin if ins else 0.0),
                        "horizon_months": (ins.forecast_horizon_months if ins else 0.0),
                    },
                }
            )

        if report.fragmentation is not None:
            frg = report.fragmentation
            panels.append(
                {
                    "title": "Fragmentation",
                    "type": "gauge",
                    "value": (frg.fragmentation_severity if frg else 0.0),
                    "max": 100,
                    "fields": {
                        "reintegration_possible": (frg.reintegration_possible if frg else True),
                        "signature": (frg.fragmentation_signature if frg else "none"),
                    },
                }
            )

        if report.extinction_risk is not None:
            ext = report.extinction_risk
            panels.append(
                {
                    "title": "Extinction Risk",
                    "type": "gauge",
                    "value": (ext.extinction_probability if ext else 0.0),
                    "max": 100,
                    "fields": {
                        "survival_horizon_years": (ext.survival_horizon_years if ext else 0.0),
                        "mitigation_effectiveness": (ext.mitigation_effectiveness if ext else 0.0),
                    },
                }
            )

        if report.continuity_score is not None:
            cnt = report.continuity_score
            panels.append(
                {
                    "title": "Existential Continuity",
                    "type": "gauge",
                    "value": (cnt.overall_existential_score if cnt else 0.0),
                    "max": 100,
                    "fields": {
                        "resilience_capacity": (cnt.resilience_capacity if cnt else 0.0),
                        "adaptation_potential": (cnt.adaptation_potential if cnt else 0.0),
                        "governance_endurance": (cnt.governance_endurance if cnt else 0.0),
                    },
                }
            )

        if report.survivability_forecast is not None:
            sur = report.survivability_forecast
            panels.append(
                {
                    "title": "Survivability Forecast",
                    "type": "gauge",
                    "value": (sur.survivability_index if sur else 0.0),
                    "max": 100,
                    "fields": {
                        "trajectory": (sur.long_term_trajectory if sur else "stable"),
                        "confidence": (sur.forecast_confidence if sur else 50.0),
                    },
                }
            )

        grafana_dashboard: dict[str, object] = {
            "dashboard": {
                "title": f"Transcendent Risk — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
