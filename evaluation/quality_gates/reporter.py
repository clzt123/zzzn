"""evaluation/quality_gates/reporter.py — export quality gate reports as JSON, Markdown, and GitHub PR comments"""
from __future__ import annotations

import json
from pathlib import Path

from evaluation.quality_gates.schemas import QualityGateReport


class GateReporter:
    """Export quality gate reports in multiple formats."""

    def __init__(self, output_dir: str = "evaluation/reports/output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: QualityGateReport) -> str:
        """Export gate report as JSON. Returns file path."""
        filepath = self.output_dir / "gates.json"
        data = report.model_dump(mode="json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        return str(filepath)

    def export_markdown(self, report: QualityGateReport) -> str:
        """Export gate report as Markdown. Returns file path."""
        filepath = self.output_dir / "gates.md"
        lines = [
            f"# Quality Gate Report",
            f"",
            f"**Report ID**: {report.report_id}  ",
            f"**Environment**: {report.environment}  ",
            f"**Overall Status**: **{report.overall_status.upper()}**  ",
            f"",
            f"## Gates",
            f"",
            f"| Gate | Value | Warning | Critical | Status |",
            f"|---|---|---|---|---|",
        ]
        for gate in report.gates:
            status_icon = {"pass": "OK", "warn": "WARN", "fail": "FAIL"}.get(
                gate.status, "?"
            )
            lines.append(
                f"| {gate.gate_name} | {gate.value:.3f} | "
                f"{gate.threshold.warning} | {gate.threshold.critical} | "
                f"{status_icon} |"
            )

        lines.extend([
            f"",
            f"## Details",
            f"",
        ])
        for gate in report.gates:
            lines.append(f"- **{gate.gate_name}**: {gate.message}")

        lines.extend([
            f"",
            f"---",
            f"",
            f"{report.summary}",
        ])

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return str(filepath)

    def format_pr_comment(self, report: QualityGateReport) -> str:
        """Format gate report as a GitHub PR comment (Markdown)."""
        status_icons = {"pass": "white_check_mark", "warn": "warning", "fail": "x"}
        overall_icon = status_icons.get(report.overall_status, "question")

        lines = [
            f"## :{overall_icon}: Quality Gates — {report.overall_status.upper()}",
            f"",
            f"**Environment**: `{report.environment}` | **Report**: `{report.report_id}`",
            f"",
            f"| Gate | Value | Status |",
            f"|---|---|---|",
        ]

        for gate in report.gates:
            icon = status_icons.get(gate.status, "grey_question")
            lines.append(
                f"| :{icon}: {gate.gate_name} | {gate.value:.3f} | {gate.status} |"
            )

        lines.append("")
        lines.append(f"**{report.summary}**")

        return "\n".join(lines)
