"""executive/reporter â?JSON, Markdown, and HTML export for executive reports"""

from __future__ import annotations

import json
from pathlib import Path

from operations.executive.schemas import ExecutiveReport


class ExecutiveReporter:
    """Exports executive reports in JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str = "executive/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: ExecutiveReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: ExecutiveReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Executive Intelligence Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append("")

        if report.weekly_summary:
            ws = report.weekly_summary
            lines.append("## Weekly Summary")
            lines.append("")
            lines.append(f"**Period:** {ws.week_start} to {ws.week_end}")
            lines.append(f"**Status:** {ws.overall_status.upper()}")
            lines.append("")
            if ws.key_highlights:
                lines.append("### Highlights")
                for h in ws.key_highlights:
                    lines.append(f"- {h}")
                lines.append("")
            if ws.key_risks:
                lines.append("### Risks")
                for r in ws.key_risks:
                    lines.append(f"- {r}")
                lines.append("")

        if report.risk_summary:
            rs = report.risk_summary
            lines.append("## Platform Risk Summary")
            lines.append("")
            lines.append(f"- **Risk Level:** {rs.risk_level.upper()}")
            lines.append(f"- **Trend:** {rs.trend}")
            lines.append(f"- **Risk Score:** {rs.risk_score}")
            if rs.top_risks:
                lines.append("- **Top Risks:**")
                for r in rs.top_risks:
                    lines.append(f"  - {r}")
            lines.append("")

        if report.reliability_trends:
            lines.append("## Reliability Trends")
            lines.append("")
            lines.append(f"| Metric | Current | Trend | Change % |")
            lines.append(f"|--------|---------|-------|----------|")
            for t in report.reliability_trends:
                lines.append(f"| {t.metric_name} | {t.current_value} | {t.trend} | {t.change_pct:+.1f}% |")
            lines.append("")

        if report.cost_efficiency:
            ce = report.cost_efficiency
            lines.append("## Cost Efficiency")
            lines.append("")
            lines.append(f"- **Period:** {ce.period}")
            lines.append(f"- **Total Tokens:** {ce.total_tokens:,}")
            lines.append(f"- **Total Cost:** ${ce.total_cost_usd:.2f}")
            lines.append(f"- **Successful Analyses:** {ce.successful_analyses}")
            lines.append(f"- **Cost per Analysis:** ${ce.cost_per_successful_analysis:.4f}")
            lines.append(f"- **Trend:** {ce.trend}")
            lines.append("")

        if report.governance_posture:
            gp = report.governance_posture
            lines.append("## AI Governance Posture")
            lines.append("")
            lines.append(f"**Overall:** {gp.overall_posture:.1f}/100 ({gp.posture_level.upper()})")
            lines.append("")
            lines.append(f"| Category | Score |")
            lines.append(f"|----------|-------|")
            lines.append(f"| Schema Compliance | {gp.schema_compliance} |")
            lines.append(f"| Cross-Layer Isolation | {gp.cross_layer_isolation} |")
            lines.append(f"| Observability Coverage | {gp.observability_coverage} |")
            lines.append(f"| Rollback Readiness | {gp.rollback_readiness} |")
            lines.append(f"| Prompt Versioning | {gp.prompt_versioning} |")
            lines.append(f"| Payload Typing | {gp.payload_typing} |")
            lines.append("")

        if report.factory_rankings:
            lines.append("## Factory Rankings")
            lines.append("")
            lines.append(f"| Rank | Factory | Score | Trend |")
            lines.append(f"|------|---------|-------|-------|")
            for f in report.factory_rankings:
                arrow = {"up": "^", "down": "v", "flat": "-"}[f.trend]
                lines.append(f"| {f.rank} | {f.factory_id} | {f.overall_score} | {arrow} |")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: ExecutiveReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.html"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Executive Report: {report.report_id}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 900px; margin: 0 auto; padding: 2rem; color: #1a1a1a; }}
h1 {{ border-bottom: 2px solid #2563eb; padding-bottom: 0.5rem; }}
h2 {{ color: #2563eb; margin-top: 2rem; }}
table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
th, td {{ text-align: left; padding: 8px 12px; border-bottom: 1px solid #e5e7eb; }}
th {{ background: #f3f4f6; font-weight: 600; }}
.status-healthy {{ color: #059669; }}
.status-warning {{ color: #d97706; }}
.status-critical {{ color: #dc2626; }}
</style>
</head>
<body>
<h1>Executive Intelligence Report: {report.report_id}</h1>
<p>Generated: {report.generated_at.isoformat()} | Version: {report.__version__}</p>
"""

        if report.weekly_summary:
            ws = report.weekly_summary
            html += f"<h2>Weekly Summary</h2>"
            html += f"<p>Period: {ws.week_start} to {ws.week_end}</p>"
            html += f"<p>Status: <span class='status-{ws.overall_status}'>{ws.overall_status.upper()}</span></p>"

        if report.governance_posture:
            gp = report.governance_posture
            html += f"<h2>Governance Posture: {gp.overall_posture:.1f}/100 ({gp.posture_level.upper()})</h2>"

        if report.summary:
            html += f"<h2>Summary</h2><p>{report.summary}</p>"

        html += "</body></html>"

        path.write_text(html, encoding="utf-8")
        return str(path)
