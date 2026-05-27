"""executive/intelligence_mesh/reporter — JSON, MD, HTML, Grafana JSON export for executive intelligence reports"""

from __future__ import annotations

import json
from pathlib import Path

from executive.intelligence_mesh.schemas import ExecutiveIntelligenceReport


class ExecutiveIntelligenceReporter:
    """Exports executive intelligence reports in JSON, MD, HTML, and Grafana JSON formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: ExecutiveIntelligenceReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: ExecutiveIntelligenceReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Executive Intelligence Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Intelligence Score:** {report.overall_intelligence_score:.1f}%")
        lines.append("")

        if report.posture_map:
            pm = report.posture_map
            lines.append("## Enterprise Posture Map")
            lines.append(f"- Global Status: **{pm.global_status}** | Trend: {pm.posture_trend}")
            lines.append(f"- Regions: {pm.total_regions} | By status: {pm.regions_by_status}")
            lines.append("")

        if report.operational_intelligence:
            oi = report.operational_intelligence
            lines.append("## Worldwide Operational Intelligence")
            lines.append(f"- Active Services: {oi.total_active_services} | Incident Rate: {oi.global_incident_rate}")
            lines.append(f"- Cross-Region Latency: {oi.cross_region_latency_ms}ms | Failover Readiness: {oi.failover_readiness_pct:.1f}%")
            lines.append("")

        if report.governance_posture:
            gp = report.governance_posture
            lines.append("## Cognitive Governance Posture")
            lines.append(f"- Total Policies: {gp.total_policies} | Auto Enforcement: {gp.automated_enforcement_pct:.1f}%")
            lines.append(f"- Active Conflicts: {gp.policy_conflicts_active} | Audit Readiness: {gp.audit_readiness_pct:.1f}%")
            lines.append("")

        if report.predictive_risk:
            pr = report.predictive_risk
            lines.append("## Predictive Enterprise Risk")
            lines.append(f"- Risk Score: {pr.enterprise_risk_score:.1f}/100 | Top Category: {pr.top_risk_category}")
            lines.append(f"- Momentum: {pr.risk_momentum} | Mitigation Readiness: {pr.mitigation_readiness_pct:.1f}%")
            lines.append("")

        if report.optimization_opportunities:
            lines.append("## Strategic Optimization Opportunities")
            for o in report.optimization_opportunities:
                lines.append(f"- **{o.opportunity_area}**: savings=${o.estimated_savings:.0f}, ROI={o.expected_roi_pct:.1f}%, complexity={o.implementation_complexity}")
            lines.append("")

        if report.autonomous_readiness:
            ar = report.autonomous_readiness
            lines.append("## Autonomous Readiness Index")
            lines.append(f"- Overall: {ar.overall_readiness_pct:.1f}% | Automation: {ar.automation_coverage_pct:.1f}%")
            lines.append(f"- Self-Healing: {ar.self_healing_coverage_pct:.1f}% | Human Gates: {ar.human_in_the_loop_gates}")
            lines.append("")

        if report.federation_map:
            fm = report.federation_map
            lines.append("## Federation Intelligence Map")
            lines.append(f"- Federated Regions: {fm.federated_regions} | Health Score: {fm.federation_health_score:.1f}")
            lines.append(f"- Cross-Fed Latency: {fm.cross_federation_latency_ms}ms | Sovereignty: {fm.data_sovereignty_compliance_pct:.1f}%")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: ExecutiveIntelligenceReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"

        score_color = "green" if report.overall_intelligence_score >= 80 else "orange" if report.overall_intelligence_score >= 50 else "red"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Executive Intelligence Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .score {{ font-size: 48px; font-weight: bold; color: {score_color}; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
    </style>
</head>
<body>
    <h1>Executive Intelligence Report</h1>
    <div class="score">{report.overall_intelligence_score:.1f}%</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    <div class="panel"><h2>Summary</h2><p>{report.summary}</p></div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: ExecutiveIntelligenceReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"

        panels: list[dict] = []
        panels.append({"title": "Intelligence Score", "type": "gauge", "value": report.overall_intelligence_score, "max": 100})

        if report.posture_map:
            status_value = {"healthy": 100, "degraded": 50, "critical": 0, "unknown": -1}
            panels.append({"title": "Enterprise Posture", "type": "stat", "value": status_value.get(report.posture_map.global_status, -1)})

        if report.predictive_risk:
            panels.append({"title": "Enterprise Risk Score", "type": "gauge", "value": report.predictive_risk.enterprise_risk_score, "max": 100})

        if report.autonomous_readiness:
            panels.append({"title": "Autonomous Readiness", "type": "gauge", "value": report.autonomous_readiness.overall_readiness_pct, "max": 100})

        if report.federation_map:
            panels.append({"title": "Federation Health", "type": "gauge", "value": report.federation_map.federation_health_score, "max": 100})

        grafana_dashboard = {
            "dashboard": {
                "title": f"Executive Intelligence — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
