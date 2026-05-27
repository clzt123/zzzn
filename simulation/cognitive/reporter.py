"""simulation/cognitive/reporter — JSON, MD, HTML export for cognitive simulation reports"""

from __future__ import annotations

import json
from pathlib import Path

from simulation.cognitive.schemas import CognitiveSimulationReport


class CognitiveSimulationReporter:
    """Exports cognitive simulation reports in JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: CognitiveSimulationReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: CognitiveSimulationReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Cognitive Simulation Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Determinism:** {report.overall_determinism_pct:.1f}%")
        lines.append("")

        if report.enterprise_replays:
            lines.append("## Enterprise Replays")
            for e in report.enterprise_replays:
                lines.append(f"- **{e.original_report_id}**: deterministic={e.deterministic}, divergence={e.divergence_pct:.1f}%")
            lines.append("")

        if report.policy_replays:
            lines.append("## Policy Replays")
            for p in report.policy_replays:
                lines.append(f"- **{p.original_policy_id}**: match={p.reasoning_match}")
            lines.append("")

        if report.region_replays:
            lines.append("## Region Replays")
            for r in report.region_replays:
                lines.append(f"- **{r.original_region_id}**: match={r.score_match}")
            lines.append("")

        if report.incident_replays:
            lines.append("## Incident Replays")
            for i in report.incident_replays:
                lines.append(f"- **{i.original_incident_id}**: match={i.priority_match}")
            lines.append("")

        if report.governance_replays:
            lines.append("## Governance Replays")
            for g in report.governance_replays:
                lines.append(f"- **{g.original_policy_id}**: match={g.compliance_match}")
            lines.append("")

        if report.strategy_replays:
            lines.append("## Strategy Replays")
            for s in report.strategy_replays:
                lines.append(f"- **{s.original_strategy_id}**: match={s.recommendation_match}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: CognitiveSimulationReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"

        all_count = len(report.enterprise_replays) + len(report.policy_replays) + len(report.region_replays) + len(report.incident_replays) + len(report.governance_replays) + len(report.strategy_replays)

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Cognitive Simulation Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .det {{ font-size: 48px; font-weight: bold; color: green; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
    </style>
</head>
<body>
    <h1>Cognitive Simulation Report</h1>
    <div class="det">{report.overall_determinism_pct:.1f}% Deterministic</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    <div class="panel">
        <h2>Replays: {all_count} total</h2>
        <ul>
            <li>Enterprise: {len(report.enterprise_replays)}</li>
            <li>Policy: {len(report.policy_replays)}</li>
            <li>Region: {len(report.region_replays)}</li>
            <li>Incident: {len(report.incident_replays)}</li>
            <li>Governance: {len(report.governance_replays)}</li>
            <li>Strategy: {len(report.strategy_replays)}</li>
        </ul>
    </div>
    <div class="panel"><h2>Summary</h2><p>{report.summary}</p></div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)
