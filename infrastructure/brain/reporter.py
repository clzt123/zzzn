"""infrastructure/brain/reporter.py — InfrastructureBrainReporter"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from infrastructure.brain.schemas import InfrastructureBrainReport


class InfrastructureBrainReporter:
    """Exports InfrastructureBrainReport to various output formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: InfrastructureBrainReport) -> str:
        """Export report as JSON to a file."""
        filepath = self.output_dir / f"{report.report_id}.json"
        data = report.model_dump(mode="json")
        data["timestamp"] = (
            report.timestamp.isoformat() if report.timestamp else ""
        )
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return str(filepath)

    def export_markdown(self, report: InfrastructureBrainReport) -> str:
        """Export report as Markdown to a file."""
        filepath = self.output_dir / f"{report.report_id}.md"
        md = self._build_markdown(report)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(md)
        return str(filepath)

    def export_html(self, report: InfrastructureBrainReport) -> str:
        """Export report as HTML to a file."""
        filepath = self.output_dir / f"{report.report_id}.html"
        html = self._build_html(report)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
        return str(filepath)

    def export_grafana_json(self, report: InfrastructureBrainReport) -> str:
        """Export report as a Grafana dashboard JSON to a file."""
        filepath = self.output_dir / f"{report.report_id}_grafana.json"
        dashboard = self._build_grafana_dashboard(report)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(dashboard, f, indent=2, default=str)
        return str(filepath)

    def _build_markdown(self, report: InfrastructureBrainReport) -> str:
        lines = [
            f"# Infrastructure Brain Report",
            f"",
            f"**Report ID:** {report.report_id}",
            f"**Timestamp:** {report.timestamp.isoformat() if report.timestamp else 'N/A'}",
            f"**Overall Score:** {report.overall_score:.2f}",
            f"",
            f"## Summary",
            f"",
            f"{report.summary}",
            f"",
            f"## Recommendations",
            f"",
        ]
        for rec in report.recommendations:
            lines.append(f"- {rec}")
        if not report.recommendations:
            lines.append("_No recommendations_")

        lines.append("")
        lines.append("## Critical Alerts")
        lines.append("")
        for alert in report.critical_alerts:
            lines.append(f"- **{alert}**")
        if not report.critical_alerts:
            lines.append("_No critical alerts_")

        if report.cognition:
            lines.append("")
            lines.append("## Infrastructure Cognition")
            lines.append(f"- Health Score: {report.cognition.overall_health_score:.2f}")
            lines.append(f"- Active Nodes: {report.cognition.active_nodes}")
            lines.append(f"- Degraded Nodes: {report.cognition.degraded_nodes}")
            lines.append(f"- Failed Nodes: {report.cognition.failed_nodes}")

        if report.capacity_forecast:
            lines.append("")
            lines.append("## Capacity Forecast")
            lines.append(f"- Predicted CPU Demand: {report.capacity_forecast.predicted_cpu_demand:.2f}%")
            lines.append(f"- Predicted Memory Demand: {report.capacity_forecast.predicted_memory_demand_gb:.2f} GB")
            lines.append(f"- Cost/Hour: ${report.capacity_forecast.predicted_cost_per_hour:.2f}")

        if report.risk_forecast:
            lines.append("")
            lines.append("## Risk Forecast")
            lines.append(f"- Overall Risk Level: **{report.risk_forecast.overall_risk_level.upper()}**")
            lines.append(f"- Vulnerability Count: {report.risk_forecast.vulnerability_count}")

        return "\n".join(lines)

    def _build_html(self, report: InfrastructureBrainReport) -> str:
        risk_color = "green"
        if report.risk_forecast and report.risk_forecast.overall_risk_level in ("high", "critical"):
            risk_color = "red"
        elif report.risk_forecast and report.risk_forecast.overall_risk_level == "medium":
            risk_color = "orange"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Infrastructure Brain Report - {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; max-width: 900px; margin: 40px auto; padding: 20px; }}
        h1 {{ color: #333; }}
        .score {{ font-size: 24px; color: {risk_color}; }}
        .section {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; }}
        .alert {{ color: red; font-weight: bold; }}
    </style>
</head>
<body>
    <h1>Infrastructure Brain Report</h1>
    <p><strong>Report ID:</strong> {report.report_id}</p>
    <p><strong>Timestamp:</strong> {report.timestamp.isoformat() if report.timestamp else 'N/A'}</p>
    <p class="score">Overall Score: {report.overall_score:.2f}</p>

    <div class="section">
        <h2>Summary</h2>
        <p>{report.summary}</p>
    </div>

    <div class="section">
        <h2>Recommendations</h2>
        <ul>
            {"".join(f'<li>{r}</li>' for r in report.recommendations) if report.recommendations else '<li>No recommendations</li>'}
        </ul>
    </div>

    <div class="section">
        <h2>Critical Alerts</h2>
        <ul>
            {"".join(f'<li class="alert">{a}</li>' for a in report.critical_alerts) if report.critical_alerts else '<li>No critical alerts</li>'}
        </ul>
    </div>
</body>
</html>"""
        return html

    def _build_grafana_dashboard(self, report: InfrastructureBrainReport) -> dict[str, Any]:
        panels: list[dict[str, Any]] = []

        if report.cognition:
            panels.append({
                "title": "Infrastructure Health",
                "type": "gauge",
                "targets": [{"expr": f"infrastructure_health_score", "format": "time_series"}],
                "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0},
            })

        if report.capacity_forecast:
            panels.append({
                "title": "Capacity Forecast",
                "type": "graph",
                "targets": [
                    {"expr": "predicted_cpu_demand", "legendFormat": "CPU %"},
                    {"expr": "predicted_memory_demand_gb", "legendFormat": "Memory GB"},
                ],
                "gridPos": {"h": 8, "w": 12, "x": 12, "y": 0},
            })

        if report.workload_cognition:
            panels.append({
                "title": "Workload Distribution",
                "type": "piechart",
                "targets": [{"expr": "workload_by_region"}],
                "gridPos": {"h": 8, "w": 8, "x": 0, "y": 8},
            })

        if report.ai_balancing:
            panels.append({
                "title": "AI-Aware Load Balancing",
                "type": "stat",
                "targets": [{"expr": f"traffic_shift_percent"}],
                "gridPos": {"h": 8, "w": 8, "x": 8, "y": 8},
            })

        if report.topology_adaptation:
            panels.append({
                "title": "Topology Health",
                "type": "gauge",
                "targets": [{"expr": "topology_health_after"}],
                "gridPos": {"h": 8, "w": 8, "x": 16, "y": 8},
            })

        if report.resilience_orchestration:
            panels.append({
                "title": "Resilience Score",
                "type": "gauge",
                "targets": [{"expr": "resilience_score"}],
                "gridPos": {"h": 8, "w": 12, "x": 0, "y": 16},
            })

        if report.risk_forecast:
            panels.append({
                "title": "Risk Level",
                "type": "stat",
                "targets": [{"expr": f'overall_risk_level', "legendFormat": "Risk"}],
                "gridPos": {"h": 8, "w": 12, "x": 12, "y": 16},
            })

        return {
            "dashboard": {
                "title": f"Infrastructure Brain - {report.report_id}",
                "panels": panels,
            }
        }
