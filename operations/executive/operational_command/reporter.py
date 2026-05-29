"""executive/operational_command/reporter â?JSON, Markdown, HTML, and Grafana export"""

from __future__ import annotations

import json
from pathlib import Path

from operations.executive.operational_command.schemas import OperationalCommandReport


class OperationalCommandReporter:
    """Exports operational command reports in JSON, Markdown, HTML, and Grafana formats."""

    def __init__(self, output_dir: str = "executive/operational_command/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: OperationalCommandReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: OperationalCommandReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append("# OperationalCommand Simulation Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Command Score:** {report.overall_command_score:.2f}")
        lines.append("")

        if report.live_operational_command_center:
            cc = report.live_operational_command_center
            lines.append("## Command Center")
            lines.append(f"- **Status:** {cc.live_status}")
            lines.append(f"- **Active Alerts:** {cc.active_alerts}")
            lines.append(f"- **Uptime:** {(cc.operational_uptime_pct if cc else 0.0):.2%}")
            lines.append(f"- **Monitored Factories:** {', '.join(cc.monitored_factories) if cc.monitored_factories else 'None'}")
            lines.append("")

        if report.factory_convergence_map:
            fc = report.factory_convergence_map
            lines.append("## Factory Convergence")
            lines.append(f"- **Converging Factories:** {fc.converging_factories}")
            lines.append(f"- **Divergence Score:** {(fc.divergence_score if fc else 0.0):.2f}")
            lines.append(f"- **Timeline:** {', '.join(fc.convergence_timeline) if fc.convergence_timeline else 'None'}")
            lines.append("")

        if report.production_truth_dashboard:
            pt = report.production_truth_dashboard
            lines.append("## Production Truth")
            lines.append(f"- **Truth Score:** {(pt.production_truth_score if pt else 0.0):.2f}")
            lines.append(f"- **Indicators:** {', '.join(pt.truth_indicators) if pt.truth_indicators else 'None'}")
            lines.append("")

        if report.operator_intervention_matrix:
            oi = report.operator_intervention_matrix
            lines.append("## Intervention Matrix")
            lines.append(f"- **Hotspots:** {oi.intervention_hotspots}")
            lines.append(f"- **Coverage:** {(oi.matrix_coverage if oi else 0.0):.2f}")
            lines.append(f"- **Severity Levels:** {', '.join(oi.intervention_severity_levels) if oi.intervention_severity_levels else 'None'}")
            lines.append("")

        if report.live_risk_posture:
            lr = report.live_risk_posture
            lines.append("## Risk Posture")
            lines.append(f"- **Risk Level:** {lr.current_risk_level}")
            lines.append(f"- **Risk Score:** {(lr.risk_posture_score if lr else 0.0):.2f}")
            lines.append(f"- **Indicators:** {', '.join(lr.risk_indicators) if lr.risk_indicators else 'None'}")
            lines.append("")

        if report.adaptation_governance_atlas:
            ag = report.adaptation_governance_atlas
            lines.append("## Adaptation Governance Atlas")
            lines.append(f"- **Coverage:** {(ag.governance_coverage if ag else 0.0):.2f}")
            lines.append(f"- **Readiness:** {(ag.adaptation_readiness if ag else 0.0):.2f}")
            lines.append(f"- **Zones:** {', '.join(ag.adaptation_zones) if ag.adaptation_zones else 'None'}")
            lines.append("")

        if report.business_value_heatmap:
            bv = report.business_value_heatmap
            lines.append("## Business Value Heatmap")
            lines.append(f"- **Intensity:** {(bv.heatmap_intensity if bv else 0.0):.2f}")
            lines.append(f"- **Distribution:** {(bv.value_distribution if bv else 0.0):.2f}")
            lines.append(f"- **Tenant:** {bv.tenant_id}")
            lines.append(f"- **Zones:** {', '.join(bv.value_zones) if bv.value_zones else 'None'}")
            lines.append("")

        if report.operational_autonomy_readiness:
            oa = report.operational_autonomy_readiness
            lines.append("## Autonomy Readiness")
            lines.append(f"- **Level:** {oa.autonomy_level}")
            lines.append(f"- **Readiness Score:** {(oa.readiness_score if oa else 0.0):.2f}")
            lines.append(f"- **Blockers:** {', '.join(oa.autonomy_blockers) if oa.autonomy_blockers else 'None'}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: OperationalCommandReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.html"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OperationalCommand Simulation Report: {report.report_id}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 900px; margin: 0 auto; padding: 2rem; color: #1a1a1a; }}
h1 {{ border-bottom: 2px solid #2563eb; padding-bottom: 0.5rem; }}
h2 {{ color: #2563eb; margin-top: 2rem; }}
table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
th, td {{ text-align: left; padding: 8px 12px; border-bottom: 1px solid #e5e7eb; }}
th {{ background: #f3f4f6; font-weight: 600; }}
.metric-good {{ color: #059669; }}
.metric-warn {{ color: #d97706; }}
.metric-bad {{ color: #dc2626; }}
</style>
</head>
<body>
<h1>OperationalCommand Simulation Report</h1>
<p><strong>Report ID:</strong> {report.report_id}</p>
<p><strong>Generated:</strong> {report.generated_at.isoformat()}</p>
<p><strong>Overall Command Score:</strong> {report.overall_command_score:.2f}</p>
"""

        if report.live_operational_command_center:
            cc = report.live_operational_command_center
            html += "<h2>Command Center</h2>"
            html += f"<p><strong>Status:</strong> {cc.live_status}</p>"
            html += f"<p><strong>Active Alerts:</strong> {cc.active_alerts}</p>"
            html += f"<p><strong>Uptime:</strong> {(cc.operational_uptime_pct if cc else 0.0):.2%}</p>"

        if report.factory_convergence_map:
            fc = report.factory_convergence_map
            html += "<h2>Factory Convergence</h2>"
            html += f"<p><strong>Divergence Score:</strong> {(fc.divergence_score if fc else 0.0):.2f}</p>"

        if report.production_truth_dashboard:
            pt = report.production_truth_dashboard
            html += "<h2>Production Truth</h2>"
            html += f"<p><strong>Truth Score:</strong> {(pt.production_truth_score if pt else 0.0):.2f}</p>"

        if report.live_risk_posture:
            lr = report.live_risk_posture
            html += "<h2>Risk Posture</h2>"
            html += f"<p><strong>Risk Level:</strong> {lr.current_risk_level}</p>"
            html += f"<p><strong>Risk Score:</strong> {(lr.risk_posture_score if lr else 0.0):.2f}</p>"

        if report.business_value_heatmap:
            bv = report.business_value_heatmap
            html += "<h2>Business Value Heatmap</h2>"
            html += f"<p><strong>Intensity:</strong> {(bv.heatmap_intensity if bv else 0.0):.2f}</p>"
            html += f"<p><strong>Tenant:</strong> {bv.tenant_id}</p>"

        if report.operational_autonomy_readiness:
            oa = report.operational_autonomy_readiness
            html += "<h2>Autonomy Readiness</h2>"
            html += f"<p><strong>Level:</strong> {oa.autonomy_level}</p>"
            html += f"<p><strong>Readiness Score:</strong> {(oa.readiness_score if oa else 0.0):.2f}</p>"

        if report.summary:
            html += f"<h2>Summary</h2><p>{report.summary}</p>"

        html += "</body></html>"

        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana(self, report: OperationalCommandReport, filename: str | None = None) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)

        panels: list[dict] = []

        if report.live_operational_command_center:
            cc = report.live_operational_command_center
            panels.append({
                "title": "Command Center Uptime",
                "type": "gauge",
                "value": round((cc.operational_uptime_pct if cc else 0.0) * 100, 2),
                "max": 100,
            })

        if report.factory_convergence_map:
            fc = report.factory_convergence_map
            panels.append({
                "title": "Convergence Score",
                "type": "gauge",
                "value": round((1.0 - (fc.divergence_score if fc else 0.0)) * 100, 2),
                "max": 100,
            })

        if report.production_truth_dashboard:
            pt = report.production_truth_dashboard
            panels.append({
                "title": "Production Truth Score",
                "type": "gauge",
                "value": round((pt.production_truth_score if pt else 0.0) * 100, 2),
                "max": 100,
            })

        if report.operator_intervention_matrix:
            oi = report.operator_intervention_matrix
            panels.append({
                "title": "Intervention Matrix Coverage",
                "type": "gauge",
                "value": round((oi.matrix_coverage if oi else 0.0) * 100, 2),
                "max": 100,
            })

        if report.live_risk_posture:
            lr = report.live_risk_posture
            panels.append({
                "title": "Risk Posture Score",
                "type": "gauge",
                "value": round((lr.risk_posture_score if lr else 0.0) * 100, 2),
                "max": 100,
            })

        if report.adaptation_governance_atlas:
            ag = report.adaptation_governance_atlas
            panels.append({
                "title": "Governance Coverage",
                "type": "gauge",
                "value": round((ag.governance_coverage if ag else 0.0) * 100, 2),
                "max": 100,
            })

        if report.business_value_heatmap:
            bv = report.business_value_heatmap
            panels.append({
                "title": "Heatmap Intensity",
                "type": "gauge",
                "value": round((bv.heatmap_intensity if bv else 0.0) * 100, 2),
                "max": 100,
            })

        if report.operational_autonomy_readiness:
            oa = report.operational_autonomy_readiness
            panels.append({
                "title": "Autonomy Readiness",
                "type": "gauge",
                "value": round((oa.readiness_score if oa else 0.0) * 100, 2),
                "max": 100,
            })

        grafana = {
            "dashboard": {
                "title": "Operational Command Center Dashboard",
                "panels": panels,
            }
        }

        fname = filename or f"{report.report_id}_grafana.json"
        path = self.output_dir / fname
        path.write_text(json.dumps(grafana, indent=2), encoding="utf-8")
        return str(path)
