from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Dict, Optional

from .schemas import RealityReplayReport


class RealityReplayReporter:
    """Exports RealityReplay reports to JSON, Markdown, and HTML."""

    def __init__(self, output_dir: str) -> None:
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def export_json(self, report: RealityReplayReport, filename: str | None = None) -> str:
        """Export report to JSON file."""
        if filename is None:
            filename = f"{report.report_id}.json"
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report.model_dump(), f, indent=2, default=str)
        return filepath

    def export_markdown(self, report: RealityReplayReport, filename: str | None = None) -> str:
        """Export report to Markdown file."""
        if filename is None:
            filename = f"{report.report_id}.md"
        filepath = os.path.join(self.output_dir, filename)

        lines = [
            "# RealityReplay Simulation Report",
            "",
            f"**Report ID:** {report.report_id}",
            f"**Generated At:** {report.generated_at.isoformat()}",
            f"**Overall Replay Score:** {report.overall_replay_score:.4f}",
            "",
            "## Summary",
            report.summary,
            "",
            "---",
            "",
            "## Component Scores",
            "",
        ]

        if report.real_production_replay:
            pr = report.real_production_replay
            lines.append(f"### Real Production Replay")
            lines.append(f"- **Replay ID:** {pr.replay_id}")
            lines.append(f"- **Replay Fidelity:** {pr.replay_fidelity:.4f}")
            lines.append(f"- **Determinism Verified:** {pr.determinism_verified}")
            lines.append(f"- **Replay Hash:** `{pr.replay_hash}`")
            lines.append("")

        if report.mes_deterministic_replay:
            mr = report.mes_deterministic_replay
            lines.append(f"### MES Deterministic Replay")
            lines.append(f"- **Replay ID:** {mr.replay_id}")
            lines.append(f"- **Replay Integrity:** {mr.replay_integrity:.4f}")
            lines.append(f"- **Deterministic Steps:** {mr.deterministic_steps}")
            lines.append(f"- **Hash Chain:** `{mr.mes_hash_chain}`")
            lines.append("")

        if report.operator_decision_replay:
            od = report.operator_decision_replay
            lines.append(f"### Operator Decision Replay")
            lines.append(f"- **Replay ID:** {od.replay_id}")
            lines.append(f"- **Decision Accuracy:** {od.decision_replay_accuracy:.4f}")
            lines.append(f"- **Actions Replayed:** {od.actions_replayed}")
            lines.append(f"- **Trace Hash:** `{od.operator_trace_hash}`")
            lines.append("")

        if report.shift_based_incident_replay:
            si = report.shift_based_incident_replay
            lines.append(f"### Shift-Based Incident Replay")
            lines.append(f"- **Replay ID:** {si.replay_id}")
            lines.append(f"- **Incident Fidelity:** {si.incident_replay_fidelity:.4f}")
            lines.append(f"- **Shifts Replayed:** {si.shifts_replayed}")
            lines.append(f"- **Timeline Hash:** `{si.shift_timeline_hash}`")
            lines.append("")

        if report.cross_factory_replay_comparison:
            cf = report.cross_factory_replay_comparison
            lines.append(f"### Cross-Factory Replay Comparison")
            lines.append(f"- **Comparison ID:** {cf.comparison_id}")
            lines.append(f"- **Cross-Factory Fidelity:** {cf.cross_factory_fidelity:.4f}")
            lines.append(f"- **Divergence Points:** {cf.divergence_points}")
            lines.append(f"- **Comparison Hash:** `{cf.comparison_hash}`")
            lines.append("")

        if report.rollback_verification_replay:
            rv = report.rollback_verification_replay
            lines.append(f"### Rollback Verification Replay")
            lines.append(f"- **Replay ID:** {rv.replay_id}")
            lines.append(f"- **Rollback Fidelity:** {rv.rollback_fidelity:.4f}")
            lines.append(f"- **Rollbacks Verified:** {rv.rollbacks_verified}")
            lines.append(f"- **Rollback Safe:** {rv.rollback_safe}")
            lines.append(f"- **Verification Hash:** `{rv.verification_hash}`")
            lines.append("")

        if report.reality_fidelity_scoring:
            fs = report.reality_fidelity_scoring
            lines.append(f"### Reality Fidelity Scoring")
            lines.append(f"- **Scoring ID:** {fs.scoring_id}")
            lines.append(f"- **Overall Fidelity:** {fs.overall_fidelity:.4f}")
            lines.append(f"- **Production Fidelity:** {fs.production_fidelity:.4f}")
            lines.append(f"- **Decision Fidelity:** {fs.decision_fidelity:.4f}")
            lines.append(f"- **Replay Fidelity Score:** {fs.replay_fidelity_score:.4f}")
            lines.append(f"- **Fidelity Hash:** `{fs.fidelity_hash}`")
            lines.append("")

        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def export_html(self, report: RealityReplayReport, filename: str | None = None) -> str:
        """Export report to HTML file."""
        if filename is None:
            filename = f"{report.report_id}.html"
        filepath = os.path.join(self.output_dir, filename)

        html_parts = [
            "<!DOCTYPE html>",
            "<html lang=\"en\">",
            "<head>",
            "<meta charset=\"UTF-8\">",
            "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\">",
            "<title>RealityReplay Simulation Report</title>",
            "<style>",
            "body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 40px;"
            " background: #0f172a; color: #e2e8f0; }",
            "h1 { color: #38bdf8; border-bottom: 2px solid #1e293b; padding-bottom: 10px; }",
            "h2 { color: #7dd3fc; margin-top: 30px; }",
            "h3 { color: #a5f3fc; }",
            "table { border-collapse: collapse; width: 100%; margin: 15px 0; }",
            "th, td { border: 1px solid #334155; padding: 10px 14px; text-align: left; }",
            "th { background: #1e293b; color: #bae6fd; }",
            "td { background: #1a2332; }",
            "tr:nth-child(even) td { background: #162032; }",
            ".score-good { color: #4ade80; font-weight: bold; }",
            ".score-warn { color: #fbbf24; font-weight: bold; }",
            ".score-bad { color: #f87171; font-weight: bold; }",
            ".hash { font-family: 'Courier New', monospace; color: #94a3b8; font-size: 0.85em; }",
            ".summary-box { background: #1e293b; border-left: 4px solid #38bdf8; padding: 15px;"
            " border-radius: 4px; margin: 15px 0; }",
            "</style>",
            "</head>",
            "<body>",
            "<h1>RealityReplay Simulation Report</h1>",
            f"<p><strong>Report ID:</strong> {report.report_id}</p>",
            f"<p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>",
            f"<p><strong>Overall Replay Score:</strong> "
            f"<span class=\"{self._score_class(report.overall_replay_score)}\">"
            f"{(report.overall_replay_score if report else 0.0):.4f}</span></p>",
            "<h2>Summary</h2>",
            f"<div class=\"summary-box\">{report.summary}</div>",
        ]

        # Add replay tables for each component
        if report.real_production_replay:
            html_parts.append(self._add_replay_table("Real Production Replay", [
                ("Replay ID", report.real_production_replay.replay_id),
                ("Replay Fidelity", f"{report.real_production_replay.replay_fidelity:.4f}"),
                ("Determinism Verified", str(report.real_production_replay.determinism_verified)),
                ("Replay Hash", f"<span class=\"hash\">{report.real_production_replay.replay_hash}</span>"),
            ]))

        if report.mes_deterministic_replay:
            html_parts.append(self._add_replay_table("MES Deterministic Replay", [
                ("Replay ID", report.mes_deterministic_replay.replay_id),
                ("Replay Integrity", f"{report.mes_deterministic_replay.replay_integrity:.4f}"),
                ("Deterministic Steps", str(report.mes_deterministic_replay.deterministic_steps)),
                ("Hash Chain", f"<span class=\"hash\">{report.mes_deterministic_replay.mes_hash_chain}</span>"),
            ]))

        if report.operator_decision_replay:
            html_parts.append(self._add_replay_table("Operator Decision Replay", [
                ("Replay ID", report.operator_decision_replay.replay_id),
                ("Decision Accuracy", f"{report.operator_decision_replay.decision_replay_accuracy:.4f}"),
                ("Actions Replayed", str(report.operator_decision_replay.actions_replayed)),
                ("Trace Hash", f"<span class=\"hash\">{report.operator_decision_replay.operator_trace_hash}</span>"),
            ]))

        if report.shift_based_incident_replay:
            html_parts.append(self._add_replay_table("Shift-Based Incident Replay", [
                ("Replay ID", report.shift_based_incident_replay.replay_id),
                ("Incident Fidelity", f"{report.shift_based_incident_replay.incident_replay_fidelity:.4f}"),
                ("Shifts Replayed", str(report.shift_based_incident_replay.shifts_replayed)),
                ("Timeline Hash", f"<span class=\"hash\">{report.shift_based_incident_replay.shift_timeline_hash}</span>"),
            ]))

        if report.cross_factory_replay_comparison:
            html_parts.append(self._add_replay_table("Cross-Factory Replay Comparison", [
                ("Comparison ID", report.cross_factory_replay_comparison.comparison_id),
                ("Cross-Factory Fidelity", f"{report.cross_factory_replay_comparison.cross_factory_fidelity:.4f}"),
                ("Divergence Points", str(report.cross_factory_replay_comparison.divergence_points)),
                ("Comparison Hash", f"<span class=\"hash\">{report.cross_factory_replay_comparison.comparison_hash}</span>"),
            ]))

        if report.rollback_verification_replay:
            html_parts.append(self._add_replay_table("Rollback Verification Replay", [
                ("Replay ID", report.rollback_verification_replay.replay_id),
                ("Rollback Fidelity", f"{report.rollback_verification_replay.rollback_fidelity:.4f}"),
                ("Rollbacks Verified", str(report.rollback_verification_replay.rollbacks_verified)),
                ("Rollback Safe", str(report.rollback_verification_replay.rollback_safe)),
                ("Verification Hash", f"<span class=\"hash\">{report.rollback_verification_replay.verification_hash}</span>"),
            ]))

        if report.reality_fidelity_scoring:
            html_parts.append(self._add_replay_table("Reality Fidelity Scoring", [
                ("Scoring ID", report.reality_fidelity_scoring.scoring_id),
                ("Overall Fidelity", f"{report.reality_fidelity_scoring.overall_fidelity:.4f}"),
                ("Production Fidelity", f"{report.reality_fidelity_scoring.production_fidelity:.4f}"),
                ("Decision Fidelity", f"{report.reality_fidelity_scoring.decision_fidelity:.4f}"),
                ("Replay Fidelity Score", f"{report.reality_fidelity_scoring.replay_fidelity_score:.4f}"),
                ("Fidelity Hash", f"<span class=\"hash\">{report.reality_fidelity_scoring.fidelity_hash}</span>"),
            ]))

        html_parts.extend([
            "</body>",
            "</html>",
        ])

        content = "\n".join(html_parts)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def _add_replay_table(self, title: str, rows: list[tuple[str, str]]) -> str:
        """Build an HTML table for a replay component."""
        parts = [f"<h3>{title}</h3>", "<table>"]
        for label, value in rows:
            parts.append(f"<tr><th>{label}</th><td>{value}</td></tr>")
        parts.append("</table>")
        return "\n".join(parts)

    def _score_class(self, score: float) -> str:
        if score >= 0.8:
            return "score-good"
        elif score >= 0.5:
            return "score-warn"
        else:
            return "score-bad"
