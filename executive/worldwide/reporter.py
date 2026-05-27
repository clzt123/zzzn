"""executive/worldwide/reporter — JSON, MD, HTML, Grafana-compatible export"""

from __future__ import annotations

import json
from pathlib import Path

from executive.worldwide.schemas import GlobalExecutiveReport


class GlobalExecutiveReporter:
    """Exports global executive reports in JSON, MD, HTML, and Grafana JSON formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # JSON
    # ------------------------------------------------------------------

    def export_json(self, report: GlobalExecutiveReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    # ------------------------------------------------------------------
    # Markdown
    # ------------------------------------------------------------------

    def export_markdown(self, report: GlobalExecutiveReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Global Executive Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Grade:** {report.overall_grade}")
        lines.append("")

        # Posture
        if report.posture:
            p = report.posture
            lines.append("## Global Operations Posture")
            lines.append(f"- **Status:** {p.overall_status}")
            lines.append(f"- Healthy: {p.regions_healthy} / Degraded: {p.regions_degraded} / Critical: {p.regions_critical}")
            lines.append(f"- Total Regions: {p.total_regions}")
            lines.append("")

        # Region Rankings
        if report.region_rankings:
            lines.append("## Region Health Rankings")
            lines.append("| Rank | Region | Score | Status | Trend |")
            lines.append("|------|--------|-------|--------|-------|")
            for r in report.region_rankings:
                lines.append(f"| {r.rank} | {r.region_id} | {r.health_score:.1f} | {r.status} | {r.trend} |")
            lines.append("")

        # Stability Map
        if report.stability_map:
            sm = report.stability_map
            lines.append("## Federation Stability Map")
            lines.append(f"- **Stability Score:** {sm.stability_score:.1f} / 100")
            if sm.unstable_regions:
                lines.append(f"- **Unstable Regions:** {', '.join(sm.unstable_regions)}")
            lines.append(f"- **Critical Paths:** {len(sm.critical_paths)} identified")
            lines.append("")

        # AI Governance
        if report.ai_governance:
            ag = report.ai_governance
            lines.append("## Global AI Governance Posture")
            lines.append(f"- **Compliance:** {ag.overall_compliance_pct:.1f}%")
            lines.append(f"- Compliant Regions: {ag.regions_compliant} / Non-Compliant: {ag.regions_non_compliant}")
            lines.append(f"- Critical Violations: {ag.critical_violations}")
            lines.append(f"- Policy Drifts: {ag.policy_drifts_detected}")
            lines.append(f"- Audit Coverage: {ag.audit_coverage_pct:.1f}%")
            lines.append("")

        # Cost Efficiencies
        if report.cost_efficiencies:
            lines.append("## Regional Cost Efficiency")
            lines.append("| Region | Monthly Cost | Cost/Req | Efficiency | Waste | Trend |")
            lines.append("|--------|-------------|----------|------------|-------|-------|")
            for ce in report.cost_efficiencies:
                lines.append(
                    f"| {ce.region_id} | ${ce.monthly_cost:.2f} | ${ce.cost_per_request:.4f} "
                    f"| {ce.efficiency_score:.1f} | {ce.waste_pct:.1f}% | {ce.trend} |"
                )
            lines.append("")

        # Worldwide Incident Map
        if report.incident_map:
            im = report.incident_map
            lines.append("## Worldwide Incident Map")
            lines.append(f"- **Total Active Incidents:** {im.total_active_incidents}")
            lines.append(f"- **Global Severity:** {im.global_severity}")
            if im.hottest_region:
                lines.append(f"- **Hottest Region:** {im.hottest_region}")
            if im.incidents_by_region:
                lines.append("- **Incidents by Region:**")
                for region, count in im.incidents_by_region.items():
                    lines.append(f"  - {region}: {count}")
            lines.append("")

        # Cascading Risk Forecast
        if report.risk_forecast:
            rf = report.risk_forecast
            lines.append("## Cascading Risk Forecast")
            lines.append(f"- **Risk Score:** {rf.risk_score:.1f} / 100")
            lines.append(f"- **Global Outage Probability:** {rf.probability_of_global_outage:.2%}")
            if rf.high_risk_regions:
                lines.append(f"- **High Risk Regions:** {', '.join(rf.high_risk_regions)}")
            if rf.recommended_preventions:
                lines.append("- **Recommended Preventions:**")
                for rec in rf.recommended_preventions:
                    lines.append(f"  - {rec}")
            lines.append("")

        # Summary
        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    # ------------------------------------------------------------------
    # HTML
    # ------------------------------------------------------------------

    def export_html(self, report: GlobalExecutiveReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"

        grade_colors = {"A": "green", "B": "blue", "C": "orange", "D": "red", "F": "darkred"}
        grade_color = grade_colors.get(report.overall_grade, "gray")
        posture_color = {"healthy": "green", "degraded": "orange", "critical": "red", "unknown": "gray"}

        posture_html = ""
        if report.posture:
            pc = posture_color.get(report.posture.overall_status, "gray")
            posture_html = f"""
        <div class="panel">
            <h2>Global Operations Posture: <span style="color:{pc}">{report.posture.overall_status.upper()}</span></h2>
            <p>Healthy: {report.posture.regions_healthy} | Degraded: {report.posture.regions_degraded} | Critical: {report.posture.regions_critical} | Total: {report.posture.total_regions}</p>
        </div>"""

        rankings_html = ""
        if report.region_rankings:
            rows = ""
            for r in report.region_rankings:
                rows += f"<tr><td>{r.rank}</td><td>{r.region_id}</td><td>{r.health_score:.1f}</td><td>{r.status}</td><td>{r.trend}</td></tr>"
            rankings_html = f"""
        <div class="panel">
            <h2>Region Rankings</h2>
            <table><tr><th>Rank</th><th>Region</th><th>Score</th><th>Status</th><th>Trend</th></tr>{rows}</table>
        </div>"""

        stability_html = ""
        if report.stability_map:
            sm = report.stability_map
            stability_html = f"""
        <div class="panel">
            <h2>Federation Stability</h2>
            <p>Score: {sm.stability_score:.1f}/100 | Unstable Regions: {len(sm.unstable_regions)}</p>
        </div>"""

        governance_html = ""
        if report.ai_governance:
            ag = report.ai_governance
            governance_html = f"""
        <div class="panel">
            <h2>AI Governance</h2>
            <p>Compliance: {ag.overall_compliance_pct:.1f}% | Violations: {ag.critical_violations} | Drifts: {ag.policy_drifts_detected}</p>
        </div>"""

        incidents_html = ""
        if report.incident_map:
            im = report.incident_map
            incidents_html = f"""
        <div class="panel">
            <h2>Worldwide Incidents</h2>
            <p>Total: {im.total_active_incidents} | Severity: {im.global_severity} | Hottest Region: {im.hottest_region}</p>
        </div>"""

        risk_html = ""
        if report.risk_forecast:
            rf = report.risk_forecast
            risk_html = f"""
        <div class="panel">
            <h2>Risk Forecast</h2>
            <p>Risk Score: {rf.risk_score:.1f}/100 | Global Outage Probability: {rf.probability_of_global_outage:.2%}</p>
        </div>"""

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Global Executive Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .grade {{ font-size: 48px; font-weight: bold; color: {grade_color}; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background: #f0f0f0; }}
    </style>
</head>
<body>
    <h1>Global Executive Report</h1>
    <div class="grade">Grade: {report.overall_grade}</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    {posture_html}
    {rankings_html}
    {stability_html}
    {governance_html}
    {incidents_html}
    {risk_html}
    <div class="panel">
        <h2>Summary</h2>
        <p>{report.summary}</p>
    </div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)

    # ------------------------------------------------------------------
    # Grafana JSON
    # ------------------------------------------------------------------

    def export_grafana_json(self, report: GlobalExecutiveReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"

        panels: list[dict] = []

        # Posture panel
        if report.posture:
            status_value = {"healthy": 100, "degraded": 50, "critical": 0, "unknown": -1}
            panels.append({
                "title": "Global Operations Posture",
                "type": "stat",
                "value": status_value.get(report.posture.overall_status, -1),
                "max": 100,
            })

        # Stability panel
        if report.stability_map:
            panels.append({
                "title": "Federation Stability Score",
                "type": "gauge",
                "value": report.stability_map.stability_score,
                "max": 100,
            })

        # Governance panel
        if report.ai_governance:
            panels.append({
                "title": "AI Governance Compliance",
                "type": "gauge",
                "value": report.ai_governance.overall_compliance_pct,
                "max": 100,
            })

        # Incident panel
        if report.incident_map:
            panels.append({
                "title": "Active Global Incidents",
                "type": "stat",
                "value": report.incident_map.total_active_incidents,
            })

        # Risk forecast panel
        if report.risk_forecast:
            panels.append({
                "title": "Cascading Risk Score",
                "type": "gauge",
                "value": report.risk_forecast.risk_score,
                "max": 100,
            })
            panels.append({
                "title": "Global Outage Probability",
                "type": "stat",
                "value": round(report.risk_forecast.probability_of_global_outage * 100, 1),
                "unit": "%",
            })

        # Cost efficiency panels
        for ce in report.cost_efficiencies:
            panels.append({
                "title": f"Cost Efficiency — {ce.region_id}",
                "type": "gauge",
                "value": ce.efficiency_score,
                "max": 100,
            })

        grafana_dashboard = {
            "dashboard": {
                "title": f"Global Executive — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
