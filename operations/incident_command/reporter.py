"""operations/incident_command/reporter — JSON and Markdown export for incident command reports"""

from __future__ import annotations

import json
from pathlib import Path

from operations.incident_command.schemas import IncidentCommandReport


class IncidentCommandReporter:
    """Exports incident command reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: IncidentCommandReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: IncidentCommandReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Incident Command Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append(f"**Result:** {report.overall_result.upper()}")
        lines.append("")

        if report.incident:
            inc = report.incident
            lines.append(f"**Incident:** {inc.incident_id}")
            lines.append(f"**State:** {inc.state}")
            lines.append(f"**Severity:** {inc.severity}")
            lines.append("")

        if report.blast_radius:
            br = report.blast_radius
            lines.append("## Blast Radius")
            lines.append("")
            lines.append(f"- **Impact:** {br.estimated_impact_pct:.1f}%")
            lines.append(f"- **Affected Services:** {', '.join(br.affected_services) if br.affected_services else 'none'}")
            lines.append(f"- **Affected Tenants:** {', '.join(br.affected_tenants) if br.affected_tenants else 'none'}")
            lines.append("")

        if report.mitigation_plan:
            mp = report.mitigation_plan
            lines.append("## Mitigation Actions")
            lines.append("")
            for a in mp.actions:
                lines.append(f"- **{a.action_type}**: {a.description} [{a.status}]")
            lines.append("")

        if report.recovery_verification:
            rv = report.recovery_verification
            lines.append("## Recovery Verification")
            lines.append("")
            lines.append(f"- **Healthy:** {rv.overall_healthy}")
            lines.append(f"- **Passed:** {rv.checks_passed} / Failed: {rv.checks_failed}")
            lines.append("")

        if report.timeline:
            lines.append("## Timeline")
            lines.append("")
            for tle in report.timeline[-10:]:
                lines.append(f"- [{tle.timestamp.isoformat()}] {tle.event_type}: {tle.description}")
            lines.append("")

        if report.summary:
            lines.append(f"## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
