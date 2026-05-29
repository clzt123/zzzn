"""operations/degradation/reporter — JSON and Markdown export for degradation reports"""

from __future__ import annotations

import json
from pathlib import Path

from operations.degradation.schemas import DegradationReport


class DegradationReporter:
    """Exports degradation reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: DegradationReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: DegradationReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Degradation Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append(f"**Result:** {report.overall_result.upper()}")
        lines.append("")

        if report.current_state:
            cs = report.current_state
            lines.append(f"**Current State:** {cs.current_state}")
            lines.append(f"**Previous State:** {cs.previous_state}")
            lines.append(f"**Revertible:** {cs.revertible}")
            lines.append("")

        if report.actions:
            lines.append("## Degradation Actions")
            lines.append("")
            for a in report.actions:
                lines.append(f"- **{a.action_type}** → {a.target} (approval: {a.human_approval_required}, revertible: {a.revertible})")
            lines.append("")

        if report.summary:
            lines.append(f"## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
