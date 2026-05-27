"""cognitive/decision/reporter — JSON, MD, HTML export for cognitive decision reports"""

from __future__ import annotations

import json
from pathlib import Path

from cognitive.decision.schemas import CognitiveDecisionReport


class CognitiveDecisionReporter:
    """Exports cognitive decision reports in JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # JSON
    # ------------------------------------------------------------------

    def export_json(self, report: CognitiveDecisionReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    # ------------------------------------------------------------------
    # Markdown
    # ------------------------------------------------------------------

    def export_markdown(self, report: CognitiveDecisionReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Cognitive Decision Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Confidence:** {report.overall_confidence:.1f}%")
        lines.append("")

        # Decisions
        if report.decisions:
            lines.append("## Decisions")
            lines.append("| Type | Label | Selected | Confidence | Rationale |")
            lines.append("|------|-------|----------|------------|-----------|")
            for d in report.decisions:
                lines.append(
                    f"| {d.decision_type} | {d.decision_label} | {d.selected_option} "
                    f"| {d.confidence:.1f}% | {d.rationale[:60]} |"
                )
            lines.append("")

        # Confidence Breakdowns
        if report.confidence_breakdowns:
            lines.append("## Confidence Breakdowns")
            lines.append("| Decision | Data Quality | Model | Historical | Environment | Composite |")
            lines.append("|----------|-------------|-------|------------|-------------|-----------|")
            for cb in report.confidence_breakdowns:
                lines.append(
                    f"| {cb.decision_ref[:20]} | {cb.data_quality_score:.1f} | {cb.model_certainty:.1f} "
                    f"| {cb.historical_accuracy:.1f} | {cb.environmental_stability:.1f} "
                    f"| {cb.composite_confidence:.1f} |"
                )
            lines.append("")

        # Policy Constraints
        if report.policy_constraints:
            lines.append("## Policy Constraints")
            lines.append("| Constraint | Policy | Type | Rule |")
            lines.append("|-----------|--------|------|------|")
            for pc in report.policy_constraints:
                lines.append(f"| {pc.constraint_id} | {pc.policy_ref} | {pc.constraint_type} | {pc.rule} |")
            lines.append("")

        # Action Plans
        if report.action_plans:
            lines.append("## Action Plans")
            for ap in report.action_plans:
                lines.append(f"- **{ap.plan_id}**: {len(ap.actions)} actions, ETR={ap.estimated_time_to_recovery:.1f}min, Risk={ap.risk_of_action:.1f}%")
            lines.append("")

        # Lineages
        if report.lineages:
            lines.append("## Decision Lineages")
            for dl in report.lineages:
                lines.append(f"- **{dl.lineage_id}**: path_length={dl.path_length}, branching={dl.branching_factor}, addr={dl.content_address}")
            lines.append("")

        # Replays
        if report.replays:
            lines.append("## Replays")
            lines.append("| Replay | Decision | Seed | Deterministic |")
            lines.append("|--------|----------|------|---------------|")
            for rp in report.replays:
                lines.append(f"| {rp.replay_id} | {rp.decision_ref[:20]} | {rp.seed} | {rp.deterministic} |")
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

    def export_html(self, report: CognitiveDecisionReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"

        confidence_color = "green" if report.overall_confidence >= 80 else "orange" if report.overall_confidence >= 50 else "red"

        decisions_rows = ""
        for d in report.decisions:
            color = "green" if d.confidence >= 80 else "orange" if d.confidence >= 50 else "red"
            decisions_rows += (
                f"<tr><td>{d.decision_type}</td><td>{d.decision_label}</td>"
                f"<td>{d.selected_option}</td><td style='color:{color}'>{d.confidence:.1f}%</td>"
                f"<td>{d.rationale[:80]}</td></tr>"
            )

        breakdown_rows = ""
        for cb in report.confidence_breakdowns:
            breakdown_rows += (
                f"<tr><td>{cb.decision_ref[:20]}</td><td>{cb.data_quality_score:.1f}</td>"
                f"<td>{cb.model_certainty:.1f}</td><td>{cb.historical_accuracy:.1f}</td>"
                f"<td>{cb.environmental_stability:.1f}</td><td>{cb.composite_confidence:.1f}</td></tr>"
            )

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Cognitive Decision Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .confidence {{ font-size: 48px; font-weight: bold; color: {confidence_color}; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background: #f0f0f0; }}
    </style>
</head>
<body>
    <h1>Cognitive Decision Report</h1>
    <div class="confidence">{report.overall_confidence:.1f}%</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>

    <div class="panel">
        <h2>Decisions ({len(report.decisions)})</h2>
        <table><tr><th>Type</th><th>Label</th><th>Selected</th><th>Confidence</th><th>Rationale</th></tr>{decisions_rows}</table>
    </div>

    <div class="panel">
        <h2>Confidence Breakdowns</h2>
        <table><tr><th>Decision</th><th>Data Quality</th><th>Model</th><th>Historical</th><th>Environment</th><th>Composite</th></tr>{breakdown_rows}</table>
    </div>

    <div class="panel">
        <h2>Action Plans ({len(report.action_plans)})</h2>
        <ul>{"".join(f"<li>{ap.plan_id}: {len(ap.actions)} actions, ETR={ap.estimated_time_to_recovery:.1f}min</li>" for ap in report.action_plans)}</ul>
    </div>

    <div class="panel">
        <h2>Summary</h2>
        <p>{report.summary}</p>
    </div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)
