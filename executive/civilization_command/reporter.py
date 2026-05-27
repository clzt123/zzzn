"""Civilization Command Reporter — exports ECC reports to multiple formats."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from executive.civilization_command.schemas import CivilizationCommandReport


class CivilizationCommandReporter:
    """Exports CivilizationCommandReport instances to JSON, Markdown, HTML, and Grafana JSON."""

    def export_json(self, report: CivilizationCommandReport, indent: int = 2) -> str:
        """Export report as a JSON string.

        Args:
            report: The civilization command report to export.
            indent: JSON indentation level.

        Returns:
            JSON-formatted string.
        """
        return json.dumps(report.model_dump(mode="json"), indent=indent, ensure_ascii=False)

    def export_markdown(self, report: CivilizationCommandReport) -> str:
        """Export report as a Markdown string.

        Args:
            report: The civilization command report to export.

        Returns:
            Markdown-formatted string.
        """
        lines: list[str] = [
            f"# Civilization Command Report",
            f"",
            f"**Report ID:** {report.report_id}",
            f"**Generated:** {report.generated_at.isoformat()}",
            f"**Overall Score:** {report.overall_civilization_score:.2f}/100",
            f"",
            f"## Summary",
            f"",
            f"{report.summary}",
            f"",
            f"## Command Posture",
            f"",
            f"| Field | Value |",
            f"| --- | --- |",
            f"| Posture ID | {report.command_posture.posture_id} |",
            f"| Overall Status | {report.command_posture.overall_status} |",
            f"| Civilization Regions | {report.command_posture.civilization_regions} |",
            f"| Stable Regions | {report.command_posture.stable_regions} |",
            f"| Degraded Regions | {report.command_posture.degraded_regions} |",
            f"| Critical Regions | {report.command_posture.critical_regions} |",
            f"| Trend | {report.command_posture.posture_trend} |",
            f"",
            f"## Intelligence Atlas",
            f"",
            f"| Field | Value |",
            f"| --- | --- |",
            f"| Atlas ID | {report.intelligence_atlas.atlas_id} |",
            f"| Mapped Regions | {report.intelligence_atlas.mapped_regions} |",
            f"| Intelligence Nodes | {report.intelligence_atlas.total_intelligence_nodes} |",
            f"| Density | {report.intelligence_atlas.intelligence_density:.4f} |",
            f"| Completeness | {report.intelligence_atlas.atlas_completeness_pct:.2f}% |",
            f"| Unmapped Zones | {len(report.intelligence_atlas.unmapped_zones)} |",
            f"",
            f"## Stability Map",
            f"",
            f"| Field | Value |",
            f"| --- | --- |",
            f"| Map ID | {report.stability_map.map_id} |",
            f"| Tracked Constitutions | {report.stability_map.tracked_constitutions} |",
            f"| Stable | {report.stability_map.stable_count} |",
            f"| Drifting | {report.stability_map.drifting_count} |",
            f"| Unstable | {report.stability_map.unstable_count} |",
            f"| Overall Stability | {report.stability_map.overall_stability_score:.2f} |",
            f"",
            f"## Entropy Heatmap",
            f"",
            f"| Field | Value |",
            f"| --- | --- |",
            f"| Heatmap ID | {report.entropy_heatmap.heatmap_id} |",
            f"| Monitored Ecosystems | {report.entropy_heatmap.monitored_ecosystems} |",
            f"| Entropy Trend | {report.entropy_heatmap.entropy_trend} |",
            f"| Heatmap Score | {report.entropy_heatmap.heatmap_score:.2f} |",
            f"",
            f"## Treaty Matrix",
            f"",
            f"| Field | Value |",
            f"| --- | --- |",
            f"| Matrix ID | {report.treaty_matrix.matrix_id} |",
            f"| Total Treaties | {report.treaty_matrix.total_treaties} |",
            f"| Active | {report.treaty_matrix.active_treaties} |",
            f"| Violations | {report.treaty_matrix.treaty_violations} |",
            f"| Compliance % | {report.treaty_matrix.treaty_compliance_pct:.2f}% |",
            f"| Pending Ratifications | {report.treaty_matrix.pending_ratifications} |",
            f"",
            f"## Existential Risk Dashboard",
            f"",
            f"| Field | Value |",
            f"| --- | --- |",
            f"| Dashboard ID | {report.existential_dashboard.dashboard_id} |",
            f"| Risk Categories | {len(report.existential_dashboard.risk_categories)} |",
            f"| Mitigated Risks | {report.existential_dashboard.mitigated_risks} |",
            f"| Unmitigated Risks | {report.existential_dashboard.unmitigated_risks} |",
            f"| Dashboard Score | {report.existential_dashboard.dashboard_score:.2f} |",
            f"",
            f"## Resilience Posture",
            f"",
            f"| Field | Value |",
            f"| --- | --- |",
            f"| Posture ID | {report.resilience_posture.posture_id} |",
            f"| Resilience Score | {report.resilience_posture.resilience_score:.2f} |",
            f"| Recovery Capability | {report.resilience_posture.recovery_capability_pct:.2f}% |",
            f"| Adaptation Capacity | {report.resilience_posture.adaptation_capacity:.2f} |",
            f"| Shock Absorption | {report.resilience_posture.shock_absorption:.2f} |",
            f"| Trajectory | {report.resilience_posture.resilience_trajectory} |",
            f"",
            f"## Evolution Readiness",
            f"",
            f"| Field | Value |",
            f"| --- | --- |",
            f"| Readiness ID | {report.evolution_readiness.readiness_id} |",
            f"| Current Autonomy | {report.evolution_readiness.current_autonomy_level:.2f} |",
            f"| Projected (30d) | {report.evolution_readiness.projected_autonomy_30d:.2f} |",
            f"| Projected (90d) | {report.evolution_readiness.projected_autonomy_90d:.2f} |",
            f"| Evolution Gates | {len(report.evolution_readiness.evolution_gates)} |",
            f"| Readiness Score | {report.evolution_readiness.readiness_score:.2f} |",
        ]

        return "\n".join(lines)

    def export_html(self, report: CivilizationCommandReport) -> str:
        """Export report as an HTML string.

        Args:
            report: The civilization command report to export.

        Returns:
            HTML-formatted string.
        """
        return _render_html(report)

    def export_grafana_json(self, report: CivilizationCommandReport) -> str:
        """Export report as a Grafana-compatible JSON dashboard model.

        Args:
            report: The civilization command report to export.

        Returns:
            Grafana JSON dashboard string.
        """
        panels: list[dict[str, Any]] = [
            {
                "title": "Overall Civilization Score",
                "type": "gauge",
                "targets": [{"expr": str(report.overall_civilization_score)}],
                "fieldConfig": {
                    "defaults": {
                        "thresholds": {
                            "steps": [
                                {"value": 0, "color": "red"},
                                {"value": 50, "color": "yellow"},
                                {"value": 75, "color": "green"},
                            ]
                        }
                    }
                },
            },
            {
                "title": "Command Posture",
                "type": "stat",
                "targets": [{"expr": str(report.command_posture.overall_status)}],
            },
            {
                "title": "Intelligence Atlas Completeness",
                "type": "stat",
                "targets": [{"expr": str(report.intelligence_atlas.atlas_completeness_pct)}],
            },
            {
                "title": "Stability Score",
                "type": "stat",
                "targets": [{"expr": str(report.stability_map.overall_stability_score)}],
            },
            {
                "title": "Entropy Heatmap Score",
                "type": "stat",
                "targets": [{"expr": str(report.entropy_heatmap.heatmap_score)}],
            },
            {
                "title": "Treaty Compliance %",
                "type": "stat",
                "targets": [{"expr": str(report.treaty_matrix.treaty_compliance_pct)}],
            },
            {
                "title": "Existential Risk Score",
                "type": "stat",
                "targets": [{"expr": str(report.existential_dashboard.dashboard_score)}],
            },
            {
                "title": "Resilience Score",
                "type": "stat",
                "targets": [{"expr": str(report.resilience_posture.resilience_score)}],
            },
            {
                "title": "Evolution Readiness Score",
                "type": "stat",
                "targets": [{"expr": str(report.evolution_readiness.readiness_score)}],
            },
        ]

        dashboard: dict[str, Any] = {
            "dashboard": {
                "title": "ECC Civilization Command Dashboard",
                "uid": f"ecc-{report.report_id}",
                "time": {"from": "now-24h", "to": "now"},
                "panels": [
                    {
                        "id": i + 1,
                        "gridPos": {"x": (i % 3) * 8, "y": (i // 3) * 8, "w": 8, "h": 8},
                        **panel,
                    }
                    for i, panel in enumerate(panels)
                ],
            },
            "overwrite": False,
        }

        return json.dumps(dashboard, indent=2, ensure_ascii=False)


def _render_html(report: CivilizationCommandReport) -> str:
    """Internal helper: render report as an HTML page.

    Args:
        report: The civilization command report.

    Returns:
        HTML string.
    """
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ECC Report — {report.report_id}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 2rem; background: #0d1117; color: #c9d1d9; }}
h1 {{ color: #58a6ff; }}
h2 {{ color: #79c0ff; border-bottom: 1px solid #30363d; padding-bottom: 0.3rem; }}
table {{ border-collapse: collapse; width: 100%; margin-bottom: 1.5rem; }}
th, td {{ padding: 0.5rem 1rem; text-align: left; border: 1px solid #30363d; }}
th {{ background: #161b22; }}
.score {{ font-size: 2rem; color: #3fb950; font-weight: bold; }}
</style>
</head>
<body>
<h1>Civilization Command Report</h1>
<p><strong>Report ID:</strong> {report.report_id}</p>
<p><strong>Generated:</strong> {report.generated_at.isoformat()}</p>
<p class="score">{report.overall_civilization_score:.2f} / 100</p>

<h2>Summary</h2>
<p>{report.summary}</p>

<h2>Command Posture</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Status</td><td>{report.command_posture.overall_status}</td></tr>
<tr><td>Stable Regions</td><td>{report.command_posture.stable_regions}</td></tr>
<tr><td>Degraded Regions</td><td>{report.command_posture.degraded_regions}</td></tr>
<tr><td>Critical Regions</td><td>{report.command_posture.critical_regions}</td></tr>
<tr><td>Trend</td><td>{report.command_posture.posture_trend}</td></tr>
</table>

<h2>Intelligence Atlas</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Mapped Regions</td><td>{report.intelligence_atlas.mapped_regions}</td></tr>
<tr><td>Intelligence Nodes</td><td>{report.intelligence_atlas.total_intelligence_nodes}</td></tr>
<tr><td>Density</td><td>{report.intelligence_atlas.intelligence_density:.4f}</td></tr>
<tr><td>Completeness</td><td>{report.intelligence_atlas.atlas_completeness_pct:.2f}%</td></tr>
</table>

<h2>Stability Map</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Tracked Constitutions</td><td>{report.stability_map.tracked_constitutions}</td></tr>
<tr><td>Stable / Drifting / Unstable</td><td>{report.stability_map.stable_count} / {report.stability_map.drifting_count} / {report.stability_map.unstable_count}</td></tr>
<tr><td>Overall Stability</td><td>{report.stability_map.overall_stability_score:.2f}</td></tr>
</table>

<h2>Entropy Heatmap</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Monitored Ecosystems</td><td>{report.entropy_heatmap.monitored_ecosystems}</td></tr>
<tr><td>Entropy Trend</td><td>{report.entropy_heatmap.entropy_trend}</td></tr>
<tr><td>Heatmap Score</td><td>{report.entropy_heatmap.heatmap_score:.2f}</td></tr>
</table>

<h2>Treaty Matrix</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Total Treaties</td><td>{report.treaty_matrix.total_treaties}</td></tr>
<tr><td>Active</td><td>{report.treaty_matrix.active_treaties}</td></tr>
<tr><td>Violations</td><td>{report.treaty_matrix.treaty_violations}</td></tr>
<tr><td>Compliance %</td><td>{report.treaty_matrix.treaty_compliance_pct:.2f}%</td></tr>
</table>

<h2>Existential Risk Dashboard</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Risk Categories</td><td>{len(report.existential_dashboard.risk_categories)}</td></tr>
<tr><td>Mitigated / Unmitigated</td><td>{report.existential_dashboard.mitigated_risks} / {report.existential_dashboard.unmitigated_risks}</td></tr>
<tr><td>Dashboard Score</td><td>{report.existential_dashboard.dashboard_score:.2f}</td></tr>
</table>

<h2>Resilience Posture</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Resilience Score</td><td>{report.resilience_posture.resilience_score:.2f}</td></tr>
<tr><td>Recovery Capability</td><td>{report.resilience_posture.recovery_capability_pct:.2f}%</td></tr>
<tr><td>Adaptation Capacity</td><td>{report.resilience_posture.adaptation_capacity:.2f}</td></tr>
<tr><td>Shock Absorption</td><td>{report.resilience_posture.shock_absorption:.2f}</td></tr>
<tr><td>Trajectory</td><td>{report.resilience_posture.resilience_trajectory}</td></tr>
</table>

<h2>Evolution Readiness</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Current Autonomy</td><td>{report.evolution_readiness.current_autonomy_level:.2f}</td></tr>
<tr><td>Projected (30d)</td><td>{report.evolution_readiness.projected_autonomy_30d:.2f}</td></tr>
<tr><td>Projected (90d)</td><td>{report.evolution_readiness.projected_autonomy_90d:.2f}</td></tr>
<tr><td>Readiness Score</td><td>{report.evolution_readiness.readiness_score:.2f}</td></tr>
</table>

</body>
</html>"""
