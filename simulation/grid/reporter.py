"""simulation/grid/reporter — JSON, MD, HTML, Grafana JSON export for simulation grid reports"""

from __future__ import annotations

import json
from pathlib import Path

from simulation.grid.schemas import SimulationGridReport


class SimulationGridReporter:
    """Exports simulation grid reports in JSON, Markdown, HTML, and Grafana JSON formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: SimulationGridReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: SimulationGridReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Simulation Grid Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Score:** {report.overall_score:.1f}%")
        lines.append(f"**Total Replays:** {report.total_replays}")
        lines.append("")

        if report.enterprise_data:
            lines.append("## Enterprise Data")
            for e in report.enterprise_data:
                lines.append(f"- Scale factor={e.scale_factor}, deployments={e.deployment_count}, regions={e.global_regions}, deterministic={e.deterministic}")
            lines.append("")

        if report.infrastructure_data:
            lines.append("## Infrastructure Data")
            for i in report.infrastructure_data:
                lines.append(f"- {i.resource_type}/{i.change_type}: recovery={i.recovery_time_ms}ms, rollback_safe={i.rollback_safe}")
            lines.append("")

        if report.governance_data:
            lines.append("## Governance Data")
            for g in report.governance_data:
                lines.append(f"- Policy {g.policy_id}: decision={g.decision_type}, status={g.compliance_status}, audit_match={g.audit_match}")
            lines.append("")

        if report.sovereignty_data:
            lines.append("## Sovereignty Data")
            for s in report.sovereignty_data:
                lines.append(f"- {s.region_code}: check={s.data_sovereignty_check}, jurisdiction={s.jurisdiction}, compliance_match={s.compliance_match}")
            lines.append("")

        if report.regional_data:
            lines.append("## Regional Data")
            for r in report.regional_data:
                lines.append(f"- {r.region_id}: latency={r.latency_ms}ms, throughput={r.throughput_mbps}mbps, availability={r.availability_pct}%")
            lines.append("")

        if report.cross_domain_data:
            lines.append("## Cross-Domain Data")
            for c in report.cross_domain_data:
                lines.append(f"- {c.source_domain} -> {c.target_domain}: integrations={c.integration_points}, coupling={c.coupling_score}")
            lines.append("")

        if report.neural_graph_data:
            lines.append("## Neural Graph Data")
            for n in report.neural_graph_data:
                lines.append(f"- {n.graph_id}: nodes={n.node_count}, edges={n.edge_count}, step={n.evolution_step}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: SimulationGridReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"
        score_color = "green" if report.overall_score >= 80 else "orange" if report.overall_score >= 50 else "red"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Simulation Grid Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .score {{ font-size: 48px; font-weight: bold; color: {score_color}; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
    </style>
</head>
<body>
    <h1>Simulation Grid Report</h1>
    <div class="score">{report.overall_score:.1f}%</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    <div class="panel">
        <h2>Replays: {report.total_replays} total across 7 domains</h2>
        <ul>
            <li>Enterprise: {len(report.enterprise_data)}</li>
            <li>Infrastructure: {len(report.infrastructure_data)}</li>
            <li>Governance: {len(report.governance_data)}</li>
            <li>Sovereignty: {len(report.sovereignty_data)}</li>
            <li>Regional: {len(report.regional_data)}</li>
            <li>Cross-Domain: {len(report.cross_domain_data)}</li>
            <li>Neural Graph: {len(report.neural_graph_data)}</li>
        </ul>
    </div>
    <div class="panel"><h2>Summary</h2><p>{report.summary}</p></div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: SimulationGridReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"
        panels: list[dict] = []

        panels.append({"title": "Overall Grid Score", "type": "gauge", "value": report.overall_score, "max": 100})
        panels.append({"title": "Total Replays", "type": "stat", "value": report.total_replays})

        if report.enterprise_data:
            panels.append({"title": "Enterprise Consistency", "type": "gauge", "value": report.enterprise_data[0].consistency_score, "max": 100})

        if report.infrastructure_data:
            panels.append({"title": "Infrastructure Recovery Time (ms)", "type": "gauge", "value": report.infrastructure_data[0].recovery_time_ms, "max": 60000})

        if report.regional_data:
            panels.append({"title": "Regional Availability", "type": "gauge", "value": report.regional_data[0].availability_pct, "max": 100})

        if report.cross_domain_data:
            panels.append({"title": "Cross-Domain Coupling Score", "type": "gauge", "value": report.cross_domain_data[0].coupling_score, "max": 100})

        grafana_dashboard = {
            "dashboard": {
                "title": f"Simulation Grid — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
