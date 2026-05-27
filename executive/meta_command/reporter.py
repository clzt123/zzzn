"""Meta-Command Reporter — exports EMC reports to JSON, Markdown, HTML, and Grafana JSON."""

from __future__ import annotations

import json
from typing import Any

from executive.meta_command.schemas import MetaCommandReport


class MetaCommandReporter:
    """Exports MetaCommandReport instances to JSON, Markdown, HTML, and Grafana JSON."""

    def export_json(self, report: MetaCommandReport, indent: int = 2) -> str:
        """Export report as a JSON string.

        Args:
            report: The meta-command report to export.
            indent: JSON indentation level.

        Returns:
            JSON-formatted string.
        """
        return json.dumps(
            report.model_dump(mode="json"), indent=indent, ensure_ascii=False
        )

    def export_markdown(self, report: MetaCommandReport) -> str:
        """Export report as a Markdown string.

        Args:
            report: The meta-command report to export.

        Returns:
            Markdown-formatted string.
        """
        lines: list[str] = _build_markdown(report)
        return "\n".join(lines)

    def export_html(self, report: MetaCommandReport) -> str:
        """Export report as an HTML string.

        Args:
            report: The meta-command report to export.

        Returns:
            HTML-formatted string.
        """
        return _render_html(report)

    def export_grafana_json(self, report: MetaCommandReport) -> str:
        """Export report as a Grafana-compatible JSON dashboard model.

        Args:
            report: The meta-command report to export.

        Returns:
            Grafana JSON dashboard string.
        """
        panels: list[dict[str, Any]] = _build_grafana_panels(report)

        dashboard: dict[str, Any] = {
            "dashboard": {
                "title": "EMC Meta-Command Dashboard",
                "uid": f"emc-{report.report_id}",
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


def _build_markdown(report: MetaCommandReport) -> list[str]:
    """Build Markdown lines for the report."""

    def _section(title: str, rows: list[tuple[str, str]]) -> list[str]:
        result: list[str] = [f"## {title}", ""]
        for field, value in rows:
            result.append(f"| {field} | {value} |")
        return result

    lines: list[str] = [
        "# Meta-Command Report",
        "",
        f"**Report ID:** {report.report_id}",
        f"**Generated:** {report.generated_at.isoformat()}",
        f"**Overall Score:** {(report.overall_meta_command_score if report.overall_meta_command_score else 0.0):.2f}/100",
        "",
        "## Summary",
        "",
        f"{report.summary}",
        "",
    ]

    if report.command_center:
        cc = report.command_center
        lines.append("## Command Center")
        lines.append("")
        lines.append("| Field | Value |")
        lines.append("| --- | --- |")
        lines.append(f"| Command ID | {cc.command_id} |")
        lines.append(f"| Active Meta-Regions | {cc.active_meta_regions} |")
        lines.append(f"| Command Status | {cc.command_status} |")
        lines.append(f"| Alert Level | {cc.meta_alert_level} |")
        lines.append(f"| Last Update | {cc.last_command_update.isoformat()} |")
        lines.append("")

    if report.governance_atlas:
        ga = report.governance_atlas
        lines.append("## Governance Atlas")
        lines.append("")
        lines.append("| Field | Value |")
        lines.append("| --- | --- |")
        lines.append(f"| Atlas ID | {ga.atlas_id} |")
        lines.append(f"| Mapped Meta-Civilizations | {ga.mapped_meta_civilizations} |")
        lines.append(f"| Transcendence Paths | {len(ga.transcendence_paths)} |")
        lines.append(f"| Atlas Completeness | {(ga.atlas_completeness if ga.atlas_completeness else 0.0):.2f} |")
        lines.append(f"| Coverage Score | {(ga.atlas_coverage_score if ga.atlas_coverage_score else 0.0):.2f} |")
        lines.append("")

    if report.coherence_heatmap:
        ch = report.coherence_heatmap
        lines.append("## Coherence Heatmap")
        lines.append("")
        lines.append("| Field | Value |")
        lines.append("| --- | --- |")
        lines.append(f"| Heatmap ID | {ch.heatmap_id} |")
        lines.append(f"| High Coherence Zones | {len(ch.high_coherence_zones)} |")
        lines.append(f"| Low Coherence Zones | {len(ch.low_coherence_zones)} |")
        lines.append(f"| Critical Fragmentation Zones | {len(ch.critical_fragmentation_zones)} |")
        lines.append(f"| Heatmap Resolution | {(ch.heatmap_resolution if ch.heatmap_resolution else 0.0):.2f} |")
        lines.append("")

    if report.immortality_topology:
        it = report.immortality_topology
        lines.append("## Immortality Topology")
        lines.append("")
        lines.append("| Field | Value |")
        lines.append("| --- | --- |")
        lines.append(f"| Topology ID | {it.topology_id} |")
        lines.append(f"| Immortality Nodes | {len(it.immortality_nodes)} |")
        lines.append(f"| Immortality Branches | {it.immortality_branches} |")
        lines.append(f"| Topology Health | {(it.topology_health if it.topology_health else 0.0):.2f} |")
        lines.append(f"| Convergence Index | {(it.convergence_index if it.convergence_index else 0.0):.4f} |")
        lines.append("")

    if report.transcendence_dashboard:
        td = report.transcendence_dashboard
        lines.append("## Transcendence Dashboard")
        lines.append("")
        lines.append("| Field | Value |")
        lines.append("| --- | --- |")
        lines.append(f"| Dashboard ID | {td.dashboard_id} |")
        lines.append(f"| Transcending Ecosystems | {td.transcending_ecosystems} |")
        lines.append(f"| Stagnant Ecosystems | {td.stagnant_ecosystems} |")
        lines.append(f"| Transcendence Trend | {td.transcendence_trend} |")
        lines.append(f"| Dashboard Completeness | {(td.dashboard_completeness if td.dashboard_completeness else 0.0):.2f} |")
        lines.append("")

    if report.survivability_matrix:
        sm = report.survivability_matrix
        lines.append("## Survivability Matrix")
        lines.append("")
        lines.append("| Field | Value |")
        lines.append("| --- | --- |")
        lines.append(f"| Matrix ID | {sm.matrix_id} |")
        lines.append(f"| Survivability Dimensions | {len(sm.survivability_dimensions)} |")
        lines.append(f"| Dimensional Scores | {len(sm.dimensional_scores)} entries |")
        lines.append(f"| Matrix Density | {(sm.matrix_density if sm.matrix_density else 0.0):.2f} |")
        lines.append(f"| Overall Survivability | {(sm.overall_survivability if sm.overall_survivability else 0.0):.2f} |")
        lines.append("")

    if report.transcendence_readiness:
        tr = report.transcendence_readiness
        lines.append("## Transcendence Readiness")
        lines.append("")
        lines.append("| Field | Value |")
        lines.append("| --- | --- |")
        lines.append(f"| Readiness ID | {tr.readiness_id} |")
        lines.append(f"| Readiness Capabilities | {len(tr.readiness_capabilities)} |")
        lines.append(f"| Readiness Percentage | {(tr.readiness_percentage if tr.readiness_percentage else 0.0):.2f} |")
        lines.append(f"| Critical Gaps | {len(tr.critical_readiness_gaps)} |")
        lines.append(f"| Readiness Trajectory | {tr.readiness_trajectory} |")
        lines.append("")

    if report.civilization_posture:
        cp = report.civilization_posture
        lines.append("## Civilization Posture")
        lines.append("")
        lines.append("| Field | Value |")
        lines.append("| --- | --- |")
        lines.append(f"| Posture ID | {cp.posture_id} |")
        lines.append(f"| Posture Dimensions | {len(cp.posture_dimensions)} |")
        lines.append(f"| Long-Term Stability | {(cp.long_term_stability if cp.long_term_stability else 0.0):.2f} |")
        lines.append(f"| Posture Trend | {cp.posture_trend} |")
        lines.append(f"| Assessed At | {cp.posture_assessed_at.isoformat()} |")
        lines.append("")

    return lines


def _build_grafana_panels(report: MetaCommandReport) -> list[dict[str, Any]]:
    """Build Grafana panel definitions from the report."""
    score = report.overall_meta_command_score or 0.0
    cc_status = report.command_center.command_status if report.command_center else "N/A"
    atlas_score = report.governance_atlas.atlas_coverage_score if report.governance_atlas else 0.0
    heatmap_res = report.coherence_heatmap.heatmap_resolution if report.coherence_heatmap else 0.0
    topo_health = report.immortality_topology.topology_health if report.immortality_topology else 0.0
    dash_comp = report.transcendence_dashboard.dashboard_completeness if report.transcendence_dashboard else 0.0
    matrix_surv = report.survivability_matrix.overall_survivability if report.survivability_matrix else 0.0
    readiness_pct = report.transcendence_readiness.readiness_percentage if report.transcendence_readiness else 0.0
    posture_stab = report.civilization_posture.long_term_stability if report.civilization_posture else 0.0

    return [
        {
            "title": "Overall Meta-Command Score",
            "type": "gauge",
            "value": score,
            "max": 100,
            "targets": [{"expr": str(score)}],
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
            "title": "Command Center Status",
            "type": "stat",
            "value": 1,
            "max": 1,
            "targets": [{"expr": str(cc_status)}],
        },
        {
            "title": "Governance Atlas Coverage",
            "type": "gauge",
            "value": atlas_score,
            "max": 100,
            "targets": [{"expr": str(atlas_score)}],
        },
        {
            "title": "Coherence Heatmap Resolution",
            "type": "gauge",
            "value": heatmap_res,
            "max": 100,
            "targets": [{"expr": str(heatmap_res)}],
        },
        {
            "title": "Immortality Topology Health",
            "type": "gauge",
            "value": topo_health,
            "max": 100,
            "targets": [{"expr": str(topo_health)}],
        },
        {
            "title": "Transcendence Dashboard Completeness",
            "type": "gauge",
            "value": dash_comp,
            "max": 100,
            "targets": [{"expr": str(dash_comp)}],
        },
        {
            "title": "Survivability Matrix Score",
            "type": "gauge",
            "value": matrix_surv,
            "max": 100,
            "targets": [{"expr": str(matrix_surv)}],
        },
        {
            "title": "Transcendence Readiness %",
            "type": "gauge",
            "value": readiness_pct,
            "max": 100,
            "targets": [{"expr": str(readiness_pct)}],
        },
        {
            "title": "Long-Term Stability",
            "type": "gauge",
            "value": posture_stab,
            "max": 100,
            "targets": [{"expr": str(posture_stab)}],
        },
    ]


def _render_html(report: MetaCommandReport) -> str:
    """Internal helper: render report as an HTML page.

    Args:
        report: The meta-command report.

    Returns:
        HTML string.
    """
    score = report.overall_meta_command_score or 0.0

    def _table(rows: list[tuple[str, str]]) -> str:
        cells = "".join(
            f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in rows
        )
        return f"<table><tr><th>Field</th><th>Value</th></tr>{cells}</table>"

    sections: list[str] = []

    # Command Center
    if report.command_center:
        cc = report.command_center
        sections.append(
            f"<h2>Command Center</h2>"
            + _table([
                ("Command ID", str(cc.command_id)),
                ("Active Meta-Regions", str(cc.active_meta_regions)),
                ("Command Status", cc.command_status),
                ("Alert Level", cc.meta_alert_level),
                ("Last Update", cc.last_command_update.isoformat()),
            ])
        )

    # Governance Atlas
    if report.governance_atlas:
        ga = report.governance_atlas
        ac = ga.atlas_completeness or 0.0
        cs = ga.atlas_coverage_score or 0.0
        sections.append(
            f"<h2>Governance Atlas</h2>"
            + _table([
                ("Atlas ID", str(ga.atlas_id)),
                ("Mapped Meta-Civilizations", str(ga.mapped_meta_civilizations)),
                ("Transcendence Paths", str(len(ga.transcendence_paths))),
                ("Atlas Completeness", f"{ac:.2f}"),
                ("Coverage Score", f"{cs:.2f}"),
            ])
        )

    # Coherence Heatmap
    if report.coherence_heatmap:
        ch = report.coherence_heatmap
        hr = ch.heatmap_resolution or 0.0
        sections.append(
            f"<h2>Coherence Heatmap</h2>"
            + _table([
                ("Heatmap ID", str(ch.heatmap_id)),
                ("High Coherence Zones", str(len(ch.high_coherence_zones))),
                ("Low Coherence Zones", str(len(ch.low_coherence_zones))),
                ("Critical Fragmentation Zones", str(len(ch.critical_fragmentation_zones))),
                ("Heatmap Resolution", f"{hr:.2f}"),
            ])
        )

    # Immortality Topology
    if report.immortality_topology:
        it = report.immortality_topology
        th = it.topology_health or 0.0
        ci = it.convergence_index or 0.0
        sections.append(
            f"<h2>Immortality Topology</h2>"
            + _table([
                ("Topology ID", str(it.topology_id)),
                ("Immortality Nodes", str(len(it.immortality_nodes))),
                ("Immortality Branches", str(it.immortality_branches)),
                ("Topology Health", f"{th:.2f}"),
                ("Convergence Index", f"{ci:.4f}"),
            ])
        )

    # Transcendence Dashboard
    if report.transcendence_dashboard:
        td = report.transcendence_dashboard
        dc = td.dashboard_completeness or 0.0
        sections.append(
            f"<h2>Transcendence Dashboard</h2>"
            + _table([
                ("Dashboard ID", str(td.dashboard_id)),
                ("Transcending Ecosystems", str(td.transcending_ecosystems)),
                ("Stagnant Ecosystems", str(td.stagnant_ecosystems)),
                ("Transcendence Trend", td.transcendence_trend),
                ("Dashboard Completeness", f"{dc:.2f}"),
            ])
        )

    # Survivability Matrix
    if report.survivability_matrix:
        sm = report.survivability_matrix
        md = sm.matrix_density or 0.0
        os_val = sm.overall_survivability or 0.0
        sections.append(
            f"<h2>Survivability Matrix</h2>"
            + _table([
                ("Matrix ID", str(sm.matrix_id)),
                ("Survivability Dimensions", str(len(sm.survivability_dimensions))),
                ("Dimensional Scores", f"{len(sm.dimensional_scores)} entries"),
                ("Matrix Density", f"{md:.2f}"),
                ("Overall Survivability", f"{os_val:.2f}"),
            ])
        )

    # Transcendence Readiness
    if report.transcendence_readiness:
        tr = report.transcendence_readiness
        rp = tr.readiness_percentage or 0.0
        sections.append(
            f"<h2>Transcendence Readiness</h2>"
            + _table([
                ("Readiness ID", str(tr.readiness_id)),
                ("Readiness Capabilities", str(len(tr.readiness_capabilities))),
                ("Readiness Percentage", f"{rp:.2f}"),
                ("Critical Gaps", str(len(tr.critical_readiness_gaps))),
                ("Readiness Trajectory", tr.readiness_trajectory),
            ])
        )

    # Civilization Posture
    if report.civilization_posture:
        cp = report.civilization_posture
        lts = cp.long_term_stability or 0.0
        sections.append(
            f"<h2>Civilization Posture</h2>"
            + _table([
                ("Posture ID", str(cp.posture_id)),
                ("Posture Dimensions", str(len(cp.posture_dimensions))),
                ("Long-Term Stability", f"{lts:.2f}"),
                ("Posture Trend", cp.posture_trend),
                ("Assessed At", cp.posture_assessed_at.isoformat()),
            ])
        )

    all_sections = "\n".join(sections)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>EMC Report — {report.report_id}</title>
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
<h1>Meta-Command Report</h1>
<p><strong>Report ID:</strong> {report.report_id}</p>
<p><strong>Generated:</strong> {report.generated_at.isoformat()}</p>
<p class="score">{score:.2f} / 100</p>

<h2>Summary</h2>
<p>{report.summary}</p>

{all_sections}

</body>
</html>"""
