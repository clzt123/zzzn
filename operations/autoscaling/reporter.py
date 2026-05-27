"""operations/autoscaling/reporter — JSON and Markdown export for autoscaling reports"""

from __future__ import annotations

import json
from pathlib import Path

from operations.autoscaling.schemas import AutoscalingReport


class AutoscalingReporter:
    """Exports autoscaling reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: AutoscalingReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: AutoscalingReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Autoscaling Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append(f"**Result:** {report.overall_result.upper()}")
        lines.append("")

        if report.decisions:
            lines.append("## Scaling Decisions")
            lines.append("")
            lines.append(f"| Decision ID | Action | Target | Current | Desired | Reason |")
            lines.append(f"|-------------|--------|--------|---------|---------|--------|")
            for d in report.decisions:
                lines.append(f"| {d.decision_id} | {d.action} | {d.target} | {d.current_count} | {d.desired_count} | {d.reason[:60]} |")
            lines.append("")

        if report.vendor_balance:
            vb = report.vendor_balance
            lines.append("## Vendor Load Balance")
            lines.append("")
            lines.append(f"**Balancer:** {vb.balancer_id}")
            if vb.current_distribution:
                for vendor, pct in vb.current_distribution.items():
                    lines.append(f"- {vendor}: {pct:.1%}")
            lines.append("")

        if report.tenant_profiles:
            lines.append("## Tenant Profiles")
            lines.append("")
            for tp in report.tenant_profiles:
                lines.append(f"- **{tp.tenant_id}**: priority={tp.priority}, min={tp.min_instances}, max={tp.max_instances}")
            lines.append("")

        if report.summary:
            lines.append(f"## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
