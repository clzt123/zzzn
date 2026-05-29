"""chaos/replay/reporter — JSON and Markdown export for chaos replay reports"""

from __future__ import annotations

import json
from pathlib import Path

from operations.chaos.replay.schemas import ReplayReport


class ReplayReporter:
    """Exports chaos replay reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "chaos/replays/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: ReplayReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: ReplayReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Chaos Replay Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append(f"**Verdict:** {report.overall_verdict.upper()}")
        lines.append("")

        if report.manifest:
            lines.append(f"**Incident:** {report.manifest.incident_name}")
            lines.append(f"**Manifest:** {report.manifest.manifest_id}")
            lines.append("")

        lines.append("## Results Summary")
        lines.append("")
        lines.append(f"| Metric | Value |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Total Scenarios | {report.total_scenarios} |")
        lines.append(f"| Passed | {report.passed_scenarios} |")
        lines.append(f"| Failed | {report.failed_scenarios} |")
        lines.append(f"| Verdict | {report.overall_verdict} |")
        lines.append("")

        if report.results:
            lines.append("## Scenario Results")
            lines.append("")
            lines.append(f"| Scenario | Type | Result | Duration (ms) |")
            lines.append(f"|----------|------|--------|---------------|")
            for r in report.results:
                status = "PASS" if r.passed else "FAIL"
                lines.append(f"| {r.scenario_id} | {r.scenario_type} | {status} | {r.duration_ms} |")
            lines.append("")

            # Show details for failed scenarios
            failed = [r for r in report.results if not r.passed]
            if failed:
                lines.append("### Failed Scenarios")
                lines.append("")
                for r in failed:
                    lines.append(f"**{r.scenario_id}**")
                    lines.append(f"- Expected: {r.expected_behavior}")
                    lines.append(f"- Actual: {r.actual_behavior}")
                    for e in r.errors:
                        lines.append(f"  - Error: {e}")
                    lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
