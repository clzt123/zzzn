"""executive/sovereign_command/reporter — JSON, MD, HTML, Grafana JSON export for sovereign command reports"""

from __future__ import annotations

import json
from pathlib import Path

from executive.sovereign_command.schemas import SovereignCommandReport


class SovereignCommandReporter:
    """Exports worldwide sovereign command center reports."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: SovereignCommandReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: SovereignCommandReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"
        lines: list[str] = []
        lines.append(f"# Worldwide Sovereign Command Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Overall Sovereign Score:** {report.overall_sovereign_score:.1f}%")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append("")

        if report.operational_posture:
            p = report.operational_posture
            lines.append("## Sovereign Operational Posture")
            lines.append(f"- Status: **{p.overall_status}** | Trend: {p.posture_trend}")
            lines.append(f"- Regions: {p.regions_monitored} (degraded={p.regions_degraded}, critical={p.regions_critical})")
            lines.append("")

        if report.governance_heatmap:
            h = report.governance_heatmap
            lines.append("## Global Governance Heatmap")
            lines.append(f"- Score: {h.heatmap_score:.1f}% | Regions: {h.total_regions}")
            lines.append(f"- High: {h.high_compliance_regions} | Medium: {h.medium_compliance_regions} | Low: {h.low_compliance_regions}")
            if h.critical_hotspots:
                lines.append(f"- Hotspots: {', '.join(h.critical_hotspots)}")
            lines.append("")

        if report.ai_sovereignty_score:
            s = report.ai_sovereignty_score
            lines.append("## AI Sovereignty Score")
            lines.append(f"- Overall: {s.overall_sovereignty_pct:.1f}% | Trajectory: {s.sovereignty_trajectory}")
            lines.append(f"- Data: {s.data_sovereignty_pct:.1f}% | Model: {s.model_sovereignty_pct:.1f}%")
            lines.append("")

        if report.cognitive_stability:
            cs = report.cognitive_stability
            lines.append("## Worldwide Cognitive Stability")
            lines.append(f"- Stability Index: {cs.stability_index:.1f} | Load: {cs.cognitive_load_score:.1f}")
            lines.append(f"- Neural Health: {cs.neural_fabric_health:.1f}% | Conflicts: {cs.semantic_conflict_count}")
            lines.append("")

        if report.neural_intelligence_map:
            n = report.neural_intelligence_map
            lines.append("## Enterprise Neural Intelligence Map")
            lines.append(f"- Domains: {len(n.connected_domains)} | Synapses: {n.active_synapses}")
            lines.append(f"- Cross-domain links: {n.cross_domain_links} | Health: {n.neural_map_health:.1f}%")
            lines.append("")

        if report.systemic_risk_forecast:
            r = report.systemic_risk_forecast
            lines.append("## Systemic Risk Forecast")
            lines.append(f"- Risk Index: {r.systemic_risk_index:.1f} | Cascade Prob: {r.cascade_probability_pct:.1f}%")
            lines.append(f"- Horizon: {r.forecast_horizon_days}d | Confidence: {r.confidence_interval:.1f}%")
            lines.append("")

        if report.infrastructure_resilience:
            ir = report.infrastructure_resilience
            lines.append("## Infrastructure Resilience Index")
            lines.append(f"- Overall: {ir.overall_resilience_pct:.1f}% | RTO: {ir.recovery_time_objective_minutes}min")
            lines.append(f"- Trajectory: {ir.resilience_trajectory}")
            lines.append("")

        if report.autonomous_readiness_trajectory:
            a = report.autonomous_readiness_trajectory
            lines.append("## Autonomous Readiness Trajectory")
            lines.append(f"- Current: {a.current_readiness_pct:.1f}% | 30d: {a.projected_readiness_30d:.1f}%")
            lines.append(f"- 90d: {a.projected_readiness_90d:.1f}% | 365d: {a.projected_readiness_365d:.1f}%")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: SovereignCommandReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"
        sc = report.overall_sovereign_score
        score_color = "green" if sc >= 80 else "orange" if sc >= 50 else "red"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Worldwide Sovereign Command Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .score {{ font-size: 48px; font-weight: bold; color: {score_color}; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
    </style>
</head>
<body>
    <h1>Worldwide Sovereign Command Report</h1>
    <div class="score">{report.overall_sovereign_score:.1f}%</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    <div class="panel"><h2>Summary</h2><p>{report.summary}</p></div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: SovereignCommandReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"
        panels: list[dict] = []

        panels.append({"title": "Sovereign Score", "type": "gauge", "value": report.overall_sovereign_score, "max": 100})

        if report.governance_heatmap:
            panels.append({"title": "Governance Heatmap", "type": "gauge", "value": report.governance_heatmap.heatmap_score, "max": 100})

        if report.ai_sovereignty_score:
            panels.append({"title": "AI Sovereignty", "type": "gauge", "value": report.ai_sovereignty_score.overall_sovereignty_pct, "max": 100})

        if report.cognitive_stability:
            panels.append({"title": "Cognitive Stability", "type": "gauge", "value": report.cognitive_stability.stability_index, "max": 100})

        if report.infrastructure_resilience:
            panels.append({"title": "Infrastructure Resilience", "type": "gauge", "value": report.infrastructure_resilience.overall_resilience_pct, "max": 100})

        grafana_dashboard = {
            "dashboard": {
                "title": f"Sovereign Command — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
