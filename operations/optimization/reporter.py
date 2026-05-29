"""optimization/reporter â?JSON and Markdown export for optimization reports"""

from __future__ import annotations

import json
from pathlib import Path

from operations.optimization.schemas import OptimizationReport


class OptimizationReporter:
    """Exports optimization reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: OptimizationReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: OptimizationReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Optimization Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append(f"**Result:** {report.overall_result.upper()}")
        lines.append(f"**Potential Improvement:** {report.total_potential_improvement_pct:.1f}% avg")
        lines.append("")

        if report.recommendations:
            lines.append("## Recommendations")
            lines.append("")
            for r in report.recommendations:
                lines.append(f"- **[{r.category}] {r.target}**: {r.current_state} â?{r.recommended_state} ({r.expected_improvement_pct:.1f}% improvement, confidence: {r.confidence:.1%})")
            lines.append("")

        if report.summary:
            lines.append(f"## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
