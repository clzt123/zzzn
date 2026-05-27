"""executive/command_center/reporter — JSON, MD, HTML, Grafana-compatible export"""

from __future__ import annotations

import json
from pathlib import Path

from executive.command_center.schemas import CommandCenterReport


class CommandCenterReporter:
    """Exports command center reports in JSON, MD, HTML, and Grafana JSON formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: CommandCenterReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: CommandCenterReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Command Center Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Posture:** {report.overall_posture.upper()}")
        lines.append("")

        if report.posture:
            p = report.posture
            lines.append("## Platform Posture")
            lines.append(f"- **Status:** {p.overall_status}")
            lines.append(f"- Active Incidents: {p.active_incidents}")
            lines.append(f"- Healthy: {p.services_healthy} / Degraded: {p.services_degraded} / Down: {p.services_down}")
            lines.append("")

        if report.factory_rankings:
            lines.append("## Factory Rankings")
            for fr in report.factory_rankings:
                lines.append(f"- #{fr.rank} **{fr.factory_id}**: {fr.score:.1f} ({fr.status})")
            lines.append("")

        if report.governance_health:
            gh = report.governance_health
            lines.append("## AI Governance Health")
            lines.append(f"- Schema Compliance: {gh.schema_compliance_pct:.1f}%")
            lines.append(f"- Cross-Layer Violations: {gh.cross_layer_violations}")
            lines.append(f"- Observability Gaps: {gh.observability_gaps}")
            lines.append("")

        if report.recovery_readiness:
            rr = report.recovery_readiness
            lines.append("## Recovery Readiness")
            lines.append(f"- **Score:** {rr.overall_score:.1f} ({rr.grade})")
            lines.append(f"- Backup Health: {rr.backup_health:.1f}%")
            lines.append(f"- Rollback Readiness: {rr.rollback_readiness:.1f}%")
            lines.append("")

        if report.summary:
            lines.append(f"## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: CommandCenterReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"
        posture_color = {"healthy": "green", "degraded": "orange", "critical": "red", "unknown": "gray"}
        color = posture_color.get(report.overall_posture, "gray")

        html = f"""<!DOCTYPE html>
<html><head><title>Command Center — {report.report_id}</title>
<style>body{{font-family:Arial,sans-serif;margin:20px}}h1{{color:#333}}.posture{{font-size:24px;font-weight:bold;color:{color}}}.panel{{margin:20px 0;padding:15px;border:1px solid #ddd;border-radius:5px}}</style>
</head><body>
<h1>Command Center Report</h1>
<div class="posture">Posture: {report.overall_posture.upper()}</div>
<p>Generated: {report.generated_at.isoformat()}</p>
<p>{report.summary}</p>
</body></html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: CommandCenterReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"
        panels = []

        if report.posture:
            panels.append({
                "title": "Platform Posture",
                "type": "stat",
                "value": 1 if report.posture.overall_status == "healthy" else 0,
            })

        if report.recovery_readiness:
            panels.append({
                "title": "Recovery Readiness",
                "type": "gauge",
                "value": report.recovery_readiness.overall_score,
                "max": 100,
            })

        grafana_dashboard = {
            "dashboard": {
                "title": f"Command Center — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
