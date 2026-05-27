"""operations/cost/reporter — JSON and Markdown export for cost intelligence reports"""

from __future__ import annotations

import json
from pathlib import Path

from operations.cost.schemas import CostIntelligenceReport


class CostReporter:
    """Exports cost intelligence reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: CostIntelligenceReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: CostIntelligenceReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Cost Intelligence Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append(f"**Result:** {report.overall_result.upper()}")
        lines.append("")

        if report.monthly_projection:
            mp = report.monthly_projection
            lines.append("## Monthly Projection")
            lines.append("")
            lines.append(f"- **Month:** {mp.month}")
            lines.append(f"- **Projected Total:** ${mp.projected_total_cost:,.2f}")
            lines.append(f"- **Range:** ${mp.lower_bound:,.2f} - ${mp.upper_bound:,.2f}")
            lines.append("")

        if report.forecasts:
            lines.append("## Vendor Forecasts")
            lines.append("")
            for f in report.forecasts:
                lines.append(f"- **{f.vendor}**: {f.trend.upper()} — ${f.projected_monthly_cost:,.2f}/mo (confidence: {f.confidence:.1%})")
            lines.append("")

        if report.vendor_breakdowns:
            lines.append("## Vendor Cost Breakdown")
            lines.append("")
            for vb in report.vendor_breakdowns:
                lines.append(f"- **{vb.vendor}**: ${vb.total_cost:,.2f} ({vb.percentage_of_total:.1f}%) — {vb.token_count:,} tokens")
            lines.append("")

        if report.anomalies:
            lines.append("## Anomalies")
            lines.append("")
            for a in report.anomalies:
                if a.is_anomaly:
                    lines.append(f"- **{a.vendor}**: Z={a.z_score:.2f}, severity={a.severity}")
            if not any(a.is_anomaly for a in report.anomalies):
                lines.append("No anomalies detected.")
            lines.append("")

        if report.idle_resources:
            lines.append("## Idle Resources")
            lines.append("")
            for r in report.idle_resources:
                if r.is_idle:
                    lines.append(f"- **{r.resource_id}** ({r.resource_type}): {r.utilization_pct:.1f}% util, ${r.estimated_monthly_waste:.2f}/mo waste")
            lines.append("")

        lines.append("## Summary")
        lines.append("")
        lines.append(f"- **Total Monthly Cost:** ${report.total_monthly_cost:,.2f}")
        lines.append(f"- **Potential Monthly Savings:** ${report.potential_monthly_savings:,.2f}")
        if report.summary:
            lines.append(f"- {report.summary}")
        lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
