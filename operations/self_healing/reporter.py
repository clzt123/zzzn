"""operations/self_healing/reporter — JSON and Markdown export for self-healing reports"""

from __future__ import annotations

import json
from pathlib import Path

from operations.self_healing.schemas import SelfHealingReport


class SelfHealingReporter:
    """Exports self-healing reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: SelfHealingReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: SelfHealingReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Self-Healing Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append(f"**Result:** {report.overall_result.upper()}")
        lines.append("")

        if report.healing_plan:
            hp = report.healing_plan
            lines.append(f"**Incident:** {hp.incident_id}")
            lines.append(f"**Plan:** {hp.plan_id}")
            if hp.confidence:
                lines.append(f"**Confidence:** {hp.confidence.confidence_score:.1%}")
            lines.append("")

            if hp.timeline:
                lines.append("## Healing Timeline")
                lines.append("")
                lines.append(f"| Step | Action Type | Target | Status |")
                lines.append(f"|------|-------------|--------|--------|")
                for step in hp.timeline:
                    at = step.action.action_type if step.action else "unknown"
                    target = step.action.target if step.action else "N/A"
                    lines.append(f"| {step.step_id} | {at} | {target} | {step.status} |")
                lines.append("")

        lines.append("## Actions Summary")
        lines.append("")
        lines.append(f"| Metric | Value |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Actions Executed | {report.actions_executed} |")
        lines.append(f"| Succeeded | {report.actions_succeeded} |")
        lines.append(f"| Failed | {report.actions_failed} |")
        lines.append(f"| Rolled Back | {report.actions_rolled_back} |")
        lines.append("")

        if report.summary:
            lines.append(f"## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
