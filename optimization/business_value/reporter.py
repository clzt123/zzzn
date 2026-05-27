from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Dict, List, Optional

from .schemas import BusinessValueReport


class BusinessValueReporter:
    """Generates JSON, Markdown, and HTML reports for business value assessments."""

    TITLE = "BusinessValue Simulation Report"

    def __init__(self, output_dir: str) -> None:
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def export_json(self, report: BusinessValueReport) -> str:
        path = os.path.join(self.output_dir, f"{report.report_id}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(report.model_dump(mode="json"), f, indent=2, default=str)
        return path

    def export_markdown(self, report: BusinessValueReport) -> str:
        path = os.path.join(self.output_dir, f"{report.report_id}.md")
        lines: List[str] = []
        lines.append(f"# {self.TITLE}")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Business Value Score:** {(report.overall_business_value_score if report else 0.0):.2f}")
        lines.append("")

        if report.cost_vs_quality_optimization:
            cq = report.cost_vs_quality_optimization
            lines.append("## Cost vs Quality Optimization")
            lines.append(f"- **Cost Savings:** {cq.cost_savings:.2f}")
            lines.append(f"- **Quality Score:** {cq.quality_score:.2f}")
            lines.append(f"- **Optimization Ratio:** {cq.optimization_ratio:.2f}")
            lines.append("")

        if report.production_throughput_intelligence:
            pt = report.production_throughput_intelligence
            lines.append("## Production Throughput Intelligence")
            lines.append(f"- **Throughput Rate:** {pt.throughput_rate:.2f}")
            lines.append(f"- **Bottleneck Count:** {pt.bottleneck_count}")
            lines.append(f"- **Efficiency Score:** {pt.efficiency_score:.2f}")
            lines.append("")

        if report.scrap_reduction_intelligence:
            sr = report.scrap_reduction_intelligence
            lines.append("## Scrap Reduction Intelligence")
            lines.append(f"- **Scrap Rate Before:** {sr.scrap_rate_before:.4f}")
            lines.append(f"- **Scrap Rate After:** {sr.scrap_rate_after:.4f}")
            lines.append(f"- **Reduction Percentage:** {sr.reduction_percentage:.2%}")
            lines.append(f"- **Categories:** {', '.join(sr.scrap_categories) if sr.scrap_categories else 'None'}")
            lines.append("")

        if report.downtime_prevention_optimization:
            dp = report.downtime_prevention_optimization
            lines.append("## Downtime Prevention Optimization")
            lines.append(f"- **Downtime Hours Before:** {dp.downtime_hours_before:.2f}")
            lines.append(f"- **Downtime Hours After:** {dp.downtime_hours_after:.2f}")
            lines.append(f"- **Prevention Score:** {dp.prevention_score:.2f}")
            lines.append(f"- **Prevented Incidents:** {dp.prevented_incidents}")
            lines.append("")

        if report.roi_scoring:
            roi = report.roi_scoring
            lines.append("## ROI Scoring")
            lines.append(f"- **Investment Cost:** {roi.investment_cost:.2f}")
            lines.append(f"- **Return Value:** {roi.return_value:.2f}")
            lines.append(f"- **ROI Ratio:** {roi.roi_ratio:.2f}")
            lines.append(f"- **Payback Period (days):** {roi.payback_period_days:.1f}")
            lines.append("")

        if report.value_attribution:
            va = report.value_attribution
            lines.append("## Value Attribution")
            lines.append(f"- **Attributed Value:** {va.attributed_value:.2f}")
            lines.append(f"- **Confidence:** {va.attribution_confidence:.2f}")
            lines.append(f"- **Lineage Hash:** {va.value_lineage_hash}")
            lines.append("")

        if report.operational_efficiency_forecast:
            ef = report.operational_efficiency_forecast
            lines.append("## Operational Efficiency Forecast")
            lines.append(f"- **Forecast Horizon (days):** {ef.forecast_horizon_days:.1f}")
            lines.append(f"- **Predicted Efficiency Gain:** {ef.predicted_efficiency_gain:.2f}")
            lines.append(f"- **Forecast Confidence:** {ef.forecast_confidence:.2f}")
            lines.append("")

        lines.append(f"**Summary:** {report.summary}")

        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return path

    def _add_replay_table(self, rows: List[tuple]) -> str:
        """Build an HTML table from list of (label, value) tuples."""
        table_rows = ""
        for label, value in rows:
            table_rows += f"<tr><td>{label}</td><td>{value}</td></tr>"
        return f"<table><thead><tr><th>Metric</th><th>Value</th></tr></thead><tbody>{table_rows}</tbody></table>"

    def export_html(self, report: BusinessValueReport) -> str:
        path = os.path.join(self.output_dir, f"{report.report_id}.html")
        parts: List[str] = []
        parts.append("<html><head><meta charset='utf-8'>")
        parts.append(f"<title>{self.TITLE}</title>")
        parts.append("<style>body{font-family:Arial,sans-serif;margin:20px}table{border-collapse:collapse;width:100%}th,td{border:1px solid #ddd;padding:8px;text-align:left}th{background-color:#4CAF50;color:white}h1{color:#333}h2{color:#555}</style>")
        parts.append("</head><body>")
        parts.append(f"<h1>{self.TITLE}</h1>")
        parts.append(f"<p><strong>Report ID:</strong> {report.report_id}</p>")
        parts.append(f"<p><strong>Generated:</strong> {report.generated_at.isoformat()}</p>")
        parts.append(f"<p><strong>Overall Business Value Score:</strong> {(report.overall_business_value_score if report else 0.0):.2f}</p>")

        if report.cost_vs_quality_optimization:
            cq = report.cost_vs_quality_optimization
            parts.append("<h2>Cost vs Quality Optimization</h2>")
            parts.append(self._add_replay_table([
                ("Cost Savings", f"{cq.cost_savings:.2f}"),
                ("Quality Score", f"{cq.quality_score:.2f}"),
                ("Optimization Ratio", f"{cq.optimization_ratio:.2f}"),
            ]))

        if report.production_throughput_intelligence:
            pt = report.production_throughput_intelligence
            parts.append("<h2>Production Throughput Intelligence</h2>")
            parts.append(self._add_replay_table([
                ("Throughput Rate", f"{pt.throughput_rate:.2f}"),
                ("Bottleneck Count", str(pt.bottleneck_count)),
                ("Efficiency Score", f"{pt.efficiency_score:.2f}"),
            ]))

        if report.scrap_reduction_intelligence:
            sr = report.scrap_reduction_intelligence
            parts.append("<h2>Scrap Reduction Intelligence</h2>")
            parts.append(self._add_replay_table([
                ("Scrap Rate Before", f"{sr.scrap_rate_before:.4f}"),
                ("Scrap Rate After", f"{sr.scrap_rate_after:.4f}"),
                ("Reduction Percentage", f"{sr.reduction_percentage:.2%}"),
            ]))

        if report.downtime_prevention_optimization:
            dp = report.downtime_prevention_optimization
            parts.append("<h2>Downtime Prevention Optimization</h2>")
            parts.append(self._add_replay_table([
                ("Downtime Hours Before", f"{dp.downtime_hours_before:.2f}"),
                ("Downtime Hours After", f"{dp.downtime_hours_after:.2f}"),
                ("Prevention Score", f"{dp.prevention_score:.2f}"),
                ("Prevented Incidents", str(dp.prevented_incidents)),
            ]))

        if report.roi_scoring:
            roi = report.roi_scoring
            parts.append("<h2>ROI Scoring</h2>")
            parts.append(self._add_replay_table([
                ("Investment Cost", f"{roi.investment_cost:.2f}"),
                ("Return Value", f"{roi.return_value:.2f}"),
                ("ROI Ratio", f"{roi.roi_ratio:.2f}"),
                ("Payback Period (days)", f"{roi.payback_period_days:.1f}"),
            ]))

        if report.value_attribution:
            va = report.value_attribution
            parts.append("<h2>Value Attribution</h2>")
            parts.append(self._add_replay_table([
                ("Attributed Value", f"{va.attributed_value:.2f}"),
                ("Confidence", f"{va.attribution_confidence:.2f}"),
                ("Lineage Hash", f"<code>{va.value_lineage_hash}</code>"),
            ]))

        if report.operational_efficiency_forecast:
            ef = report.operational_efficiency_forecast
            parts.append("<h2>Operational Efficiency Forecast</h2>")
            parts.append(self._add_replay_table([
                ("Forecast Horizon (days)", f"{ef.forecast_horizon_days:.1f}"),
                ("Predicted Efficiency Gain", f"{ef.predicted_efficiency_gain:.2f}"),
                ("Forecast Confidence", f"{ef.forecast_confidence:.2f}"),
            ]))

        parts.append(f"<p><strong>Summary:</strong> {report.summary}</p>")
        parts.append("</body></html>")

        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(parts))
        return path
