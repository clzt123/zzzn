"""strategy/reporter â?JSON, MD, HTML export for autonomous strategy reports"""

from __future__ import annotations

import json
from pathlib import Path

from operations.optimization.strategy.schemas import AutonomousStrategyReport


class AutonomousStrategyReporter:
    """Exports autonomous strategy reports in JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: AutonomousStrategyReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: AutonomousStrategyReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Autonomous Strategy Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Strategy Score:** {report.overall_strategy_score:.1f}%")
        lines.append("")

        if report.scaling_strategies:
            lines.append("## Scaling Strategies")
            for s in report.scaling_strategies:
                lines.append(f"- **{s.target_component}**: {s.scaling_direction} ({s.current_scale}→{s.recommended_scale}), confidence={s.confidence:.1f}%")
            lines.append("")

        if report.degradation_plans:
            lines.append("## Degradation Plans")
            for d in report.degradation_plans:
                lines.append(f"- **{d.service_id}**: {len(d.degradation_levels)} levels, current={d.current_level}")
            lines.append("")

        if report.recovery_optimizations:
            lines.append("## Recovery Optimizations")
            for r in report.recovery_optimizations:
                lines.append(f"- **{r.optimized_strategy}**: +{r.improvement_pct:.1f}%, savings=${r.cost_savings:.0f}")
            lines.append("")

        if report.vendor_simulations:
            lines.append("## Vendor Simulations")
            for v in report.vendor_simulations:
                lines.append(f"- Recommended: **{v.recommended_vendor}** ({v.vendors_evaluated} evaluated)")
            lines.append("")

        if report.horizon_plans:
            lines.append("## Long-Horizon Plans")
            for h in report.horizon_plans:
                lines.append(f"- **{h.horizon_months}mo**: target={h.target_reliability}%, projected={h.projected_reliability}%, investment=${h.investment_required:.0f}")
            lines.append("")

        if report.recommendations:
            lines.append("## Recommendations")
            for r in report.recommendations:
                lines.append(f"- [{r.urgency}] **{r.title}**: {r.description} (impact={r.expected_impact:.1f}%)")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: AutonomousStrategyReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"

        rec_rows = ""
        for r in report.recommendations:
            rec_rows += f"<li>[{r.urgency}] <strong>{r.title}</strong>: {r.description}</li>"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Autonomous Strategy Report â?{report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .score {{ font-size: 48px; font-weight: bold; color: green; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; }}
        th {{ background: #f0f0f0; }}
    </style>
</head>
<body>
    <h1>Autonomous Strategy Report</h1>
    <div class="score">{report.overall_strategy_score:.1f}%</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    <div class="panel"><h2>Recommendations</h2><ul>{rec_rows}</ul></div>
    <div class="panel"><h2>Summary</h2><p>{report.summary}</p></div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)
