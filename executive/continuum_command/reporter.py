"""Continuum Command Reporter -- exports ECCX reports to multiple formats."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from executive.continuum_command.schemas import ContinuumCommandReport


class ContinuumCommandReporter:
    """Exports ContinuumCommandReport instances to JSON, Markdown, HTML, and Grafana JSON."""

    def export_json(
        self, report: ContinuumCommandReport, indent: int = 2
    ) -> str:
        """Export report as a JSON string.

        Args:
            report: The continuum command report to export.
            indent: JSON indentation level.

        Returns:
            JSON-formatted string.
        """
        return json.dumps(
            report.model_dump(mode="json"), indent=indent, ensure_ascii=False
        )

    def export_markdown(self, report: ContinuumCommandReport) -> str:
        """Export report as a Markdown string.

        Args:
            report: The continuum command report to export.

        Returns:
            Markdown-formatted string.
        """
        lines: list[str] = [
            f"# Continuum Command Report",
            f"",
            f"**Report ID:** {report.report_id}",
            f"**Generated:** {report.generated_at.isoformat()}",
            f"**Overall Score:** {report.overall_continuum_command_score:.2f}/100",
            f"",
            f"## Summary",
            f"",
            f"{report.summary}",
            f"",
            f"## Command Center",
            f"",
        ]

        if report.command_center:
            cc = report.command_center
            lines.extend([
                f"| Field | Value |",
                f"| --- | --- |",
                f"| Command ID | {cc.command_id} |",
                f"| Active Continuum Regions | {cc.active_continuum_regions} |",
                f"| Command Status | {cc.command_status} |",
                f"| Alert Level | {cc.continuum_alert_level} |",
                f"| Last Updated | {cc.last_command_update.isoformat()} |",
                f"",
            ])
        else:
            lines.extend(["*No command center data available.*", ""])

        lines.extend(["## Continuity Atlas", ""])

        if report.continuity_atlas:
            ca = report.continuity_atlas
            lines.extend([
                f"| Field | Value |",
                f"| --- | --- |",
                f"| Atlas ID | {ca.atlas_id} |",
                f"| Mapped Civilizations | {ca.mapped_civilizations} |",
                f"| Continuity Paths | {len(ca.continuity_paths)} |",
                f"| Atlas Completeness | {ca.atlas_completeness:.2f}% |",
                f"| Atlas Health | {ca.atlas_health:.2f} |",
                f"",
            ])
        else:
            lines.extend(["*No continuity atlas data available.*", ""])

        lines.extend(["## Existential Governance Heatmap", ""])

        if report.existential_heatmap:
            eh = report.existential_heatmap
            lines.extend([
                f"| Field | Value |",
                f"| --- | --- |",
                f"| Heatmap ID | {eh.heatmap_id} |",
                f"| High Risk Zones | {len(eh.high_risk_zones)} |",
                f"| Medium Risk Zones | {len(eh.medium_risk_zones)} |",
                f"| Low Risk Zones | {len(eh.low_risk_zones)} |",
                f"| Heatmap Coverage | {eh.heatmap_coverage:.2f}% |",
                f"",
            ])
        else:
            lines.extend(["*No existential heatmap data available.*", ""])

        lines.extend(["## Ecosystem Survivability Dashboard", ""])

        if report.survivability_dashboard:
            sd = report.survivability_dashboard
            lines.extend([
                f"| Field | Value |",
                f"| --- | --- |",
                f"| Dashboard ID | {sd.dashboard_id} |",
                f"| Tracked Ecosystems | {sd.tracked_ecosystems} |",
                f"| Critical Ecosystems | {sd.critical_ecosystems} |",
                f"| Survivability Trend | {sd.survivability_trend} |",
                f"| Dashboard Score | {sd.dashboard_score:.2f} |",
                f"",
            ])
        else:
            lines.extend(["*No survivability dashboard data available.*", ""])

        lines.extend(["## Constitutional Evolution Topology", ""])

        if report.evolution_topology:
            et = report.evolution_topology
            lines.extend([
                f"| Field | Value |",
                f"| --- | --- |",
                f"| Topology ID | {et.topology_id} |",
                f"| Evolution Nodes | {len(et.evolution_nodes)} |",
                f"| Evolution Branches | {et.evolution_branches} |",
                f"| Topology Coherence | {et.topology_coherence:.2f} |",
                f"| Convergence Patterns | {len(et.convergence_patterns)} |",
                f"",
            ])
        else:
            lines.extend(["*No evolution topology data available.*", ""])

        lines.extend(["## Supra-Intelligence Coordination Map", ""])

        if report.coordination_map:
            cm = report.coordination_map
            lines.extend([
                f"| Field | Value |",
                f"| --- | --- |",
                f"| Map ID | {cm.map_id} |",
                f"| Coordinated Intelligences | {cm.coordinated_intelligences} |",
                f"| Coordination Channels | {cm.coordination_channels} |",
                f"| Sync Health | {cm.sync_health:.2f} |",
                f"| Map Resolution | {cm.map_resolution:.2f} |",
                f"",
            ])
        else:
            lines.extend(["*No coordination map data available.*", ""])

        lines.extend(["## Long-Horizon Resilience Posture", ""])

        if report.resilience_posture:
            rp = report.resilience_posture
            lines.extend([
                f"| Field | Value |",
                f"| --- | --- |",
                f"| Posture ID | {rp.posture_id} |",
                f"| Resilience Dimensions | {len(rp.resilience_dimensions)} |",
                f"| Long-Term Resilience | {rp.long_term_resilience:.2f} |",
                f"| Posture Trend | {rp.posture_trend} |",
                f"| Assessed At | {rp.posture_assessed_at.isoformat()} |",
                f"",
            ])
        else:
            lines.extend(["*No resilience posture data available.*", ""])

        lines.extend(["## Autonomous Continuity Readiness", ""])

        if report.continuity_readiness:
            cr = report.continuity_readiness
            lines.extend([
                f"| Field | Value |",
                f"| --- | --- |",
                f"| Readiness ID | {cr.readiness_id} |",
                f"| Autonomous Capabilities | {len(cr.autonomous_capabilities)} |",
                f"| Readiness Percentage | {cr.readiness_percentage:.2f}% |",
                f"| Critical Gaps | {len(cr.critical_gaps)} |",
                f"| Readiness Trajectory | {cr.readiness_trajectory} |",
            ])
        else:
            lines.extend(["*No continuity readiness data available.*"])

        return "\n".join(lines)

    def export_html(self, report: ContinuumCommandReport) -> str:
        """Export report as an HTML string.

        Args:
            report: The continuum command report to export.

        Returns:
            HTML-formatted string.
        """
        return _render_html(report)

    def export_grafana_json(self, report: ContinuumCommandReport) -> str:
        """Export report as a Grafana-compatible JSON dashboard model.

        Args:
            report: The continuum command report to export.

        Returns:
            Grafana JSON dashboard string.
        """
        panels: list[dict[str, Any]] = [
            {
                "title": "Overall Continuum Command Score",
                "type": "gauge",
                "targets": [
                    {"expr": str(report.overall_continuum_command_score)}
                ],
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
                "value": report.overall_continuum_command_score,
                "max": 100,
            },
            {
                "title": "Active Continuum Regions",
                "type": "gauge",
                "targets": [
                    {
                        "expr": str(
                            report.command_center.active_continuum_regions
                            if report.command_center
                            else 0
                        )
                    }
                ],
                "value": (
                    report.command_center.active_continuum_regions
                    if report.command_center
                    else 0
                ),
                "max": 100,
            },
            {
                "title": "Command Status",
                "type": "stat",
                "targets": [
                    {
                        "expr": (
                            report.command_center.command_status
                            if report.command_center
                            else "STANDBY"
                        )
                    }
                ],
            },
            {
                "title": "Atlas Health",
                "type": "stat",
                "targets": [
                    {
                        "expr": str(
                            report.continuity_atlas.atlas_health
                            if report.continuity_atlas
                            else 0.0
                        )
                    }
                ],
            },
            {
                "title": "Heatmap Coverage",
                "type": "stat",
                "targets": [
                    {
                        "expr": str(
                            report.existential_heatmap.heatmap_coverage
                            if report.existential_heatmap
                            else 0.0
                        )
                    }
                ],
            },
            {
                "title": "Survivability Dashboard Score",
                "type": "stat",
                "targets": [
                    {
                        "expr": str(
                            report.survivability_dashboard.dashboard_score
                            if report.survivability_dashboard
                            else 0.0
                        )
                    }
                ],
            },
            {
                "title": "Topology Coherence",
                "type": "stat",
                "targets": [
                    {
                        "expr": str(
                            report.evolution_topology.topology_coherence
                            if report.evolution_topology
                            else 0.0
                        )
                    }
                ],
            },
            {
                "title": "Sync Health",
                "type": "stat",
                "targets": [
                    {
                        "expr": str(
                            report.coordination_map.sync_health
                            if report.coordination_map
                            else 0.0
                        )
                    }
                ],
            },
            {
                "title": "Long-Term Resilience",
                "type": "stat",
                "targets": [
                    {
                        "expr": str(
                            report.resilience_posture.long_term_resilience
                            if report.resilience_posture
                            else 0.0
                        )
                    }
                ],
            },
            {
                "title": "Readiness Percentage",
                "type": "stat",
                "targets": [
                    {
                        "expr": str(
                            report.continuity_readiness.readiness_percentage
                            if report.continuity_readiness
                            else 0.0
                        )
                    }
                ],
            },
        ]

        dashboard: dict[str, Any] = {
            "dashboard": {
                "title": "Continuum Command Dashboard",
                "uid": f"eccx-{report.report_id}",
                "time": {"from": "now-24h", "to": "now"},
                "panels": [
                    {
                        "id": i + 1,
                        "gridPos": {
                            "x": (i % 3) * 8,
                            "y": (i // 3) * 8,
                            "w": 8,
                            "h": 8,
                        },
                        **panel,
                    }
                    for i, panel in enumerate(panels)
                ],
            },
            "overwrite": False,
        }

        return json.dumps(dashboard, indent=2, ensure_ascii=False)


def _render_html(report: ContinuumCommandReport) -> str:
    """Internal helper: render report as an HTML page.

    Args:
        report: The continuum command report.

    Returns:
        HTML string.
    """
    cc = report.command_center
    ca = report.continuity_atlas
    eh = report.existential_heatmap
    sd = report.survivability_dashboard
    et = report.evolution_topology
    cm = report.coordination_map
    rp = report.resilience_posture
    cr = report.continuity_readiness

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>ECCX Report -- {report.report_id}</title>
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
<h1>Continuum Command Report</h1>
<p><strong>Report ID:</strong> {report.report_id}</p>
<p><strong>Generated:</strong> {report.generated_at.isoformat()}</p>
<p class="score">{report.overall_continuum_command_score:.2f} / 100</p>

<h2>Summary</h2>
<p>{report.summary}</p>

<h2>Command Center</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Command ID</td><td>{cc.command_id if cc else 'N/A'}</td></tr>
<tr><td>Active Regions</td><td>{cc.active_continuum_regions if cc else 0}</td></tr>
<tr><td>Command Status</td><td>{cc.command_status if cc else 'N/A'}</td></tr>
<tr><td>Alert Level</td><td>{cc.continuum_alert_level if cc else 'N/A'}</td></tr>
<tr><td>Last Updated</td><td>{cc.last_command_update.isoformat() if cc else 'N/A'}</td></tr>
</table>

<h2>Continuity Atlas</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Mapped Civilizations</td><td>{ca.mapped_civilizations if ca else 0}</td></tr>
<tr><td>Continuity Paths</td><td>{len(ca.continuity_paths) if ca else 0}</td></tr>
<tr><td>Atlas Completeness</td><td>{ca.atlas_completeness:.2f}%</td></tr>
<tr><td>Atlas Health</td><td>{ca.atlas_health:.2f}</td></tr>
</table>

<h2>Existential Governance Heatmap</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>High Risk Zones</td><td>{len(eh.high_risk_zones) if eh else 0}</td></tr>
<tr><td>Medium Risk Zones</td><td>{len(eh.medium_risk_zones) if eh else 0}</td></tr>
<tr><td>Low Risk Zones</td><td>{len(eh.low_risk_zones) if eh else 0}</td></tr>
<tr><td>Heatmap Coverage</td><td>{eh.heatmap_coverage:.2f}%</td></tr>
</table>

<h2>Ecosystem Survivability Dashboard</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Tracked Ecosystems</td><td>{sd.tracked_ecosystems if sd else 0}</td></tr>
<tr><td>Critical Ecosystems</td><td>{sd.critical_ecosystems if sd else 0}</td></tr>
<tr><td>Survivability Trend</td><td>{sd.survivability_trend if sd else 'N/A'}</td></tr>
<tr><td>Dashboard Score</td><td>{sd.dashboard_score:.2f}</td></tr>
</table>

<h2>Constitutional Evolution Topology</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Evolution Nodes</td><td>{len(et.evolution_nodes) if et else 0}</td></tr>
<tr><td>Evolution Branches</td><td>{et.evolution_branches if et else 0}</td></tr>
<tr><td>Topology Coherence</td><td>{(et.topology_coherence if et else 0.0):.2f}</td></tr>
<tr><td>Convergence Patterns</td><td>{len(et.convergence_patterns) if et else 0}</td></tr>
</table>

<h2>Supra-Intelligence Coordination Map</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Coordinated Intelligences</td><td>{cm.coordinated_intelligences if cm else 0}</td></tr>
<tr><td>Coordination Channels</td><td>{cm.coordination_channels if cm else 0}</td></tr>
<tr><td>Sync Health</td><td>{(cm.sync_health if cm else 0.0):.2f}</td></tr>
<tr><td>Map Resolution</td><td>{(cm.map_resolution if cm else 0.0):.2f}</td></tr>
</table>

<h2>Long-Horizon Resilience Posture</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Resilience Dimensions</td><td>{len(rp.resilience_dimensions) if rp else 0}</td></tr>
<tr><td>Long-Term Resilience</td><td>{(rp.long_term_resilience if rp else 0.0):.2f}</td></tr>
<tr><td>Posture Trend</td><td>{rp.posture_trend if rp else 'N/A'}</td></tr>
<tr><td>Assessed At</td><td>{rp.posture_assessed_at.isoformat() if rp else 'N/A'}</td></tr>
</table>

<h2>Autonomous Continuity Readiness</h2>
<table><tr><th>Field</th><th>Value</th></tr>
<tr><td>Autonomous Capabilities</td><td>{len(cr.autonomous_capabilities) if cr else 0}</td></tr>
<tr><td>Readiness Percentage</td><td>{cr.readiness_percentage:.2f}%</td></tr>
<tr><td>Critical Gaps</td><td>{len(cr.critical_gaps) if cr else 0}</td></tr>
<tr><td>Readiness Trajectory</td><td>{cr.readiness_trajectory if cr else 'N/A'}</td></tr>
</table>

</body>
</html>"""
