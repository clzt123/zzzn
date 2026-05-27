"""neural/fabric/reporter — JSON, Markdown, HTML, and Grafana JSON export"""

from __future__ import annotations

import json
from pathlib import Path

from neural.fabric.schemas import NeuralFabricReport


class NeuralFabricReporter:
    """Exports neural fabric reports in JSON, Markdown, HTML, and Grafana formats."""

    def __init__(self, output_dir: str = "neural/fabric/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: NeuralFabricReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: NeuralFabricReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Neural Fabric Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append(f"**Overall Status:** {report.overall_status.upper()}")
        lines.append("")

        if report.semantic_graph:
            sg = report.semantic_graph
            lines.append("## Enterprise Semantic Graph")
            lines.append("")
            lines.append(f"- **Nodes:** {sg.total_nodes}")
            lines.append(f"- **Edges:** {sg.total_edges}")
            lines.append(f"- **Density:** {sg.semantic_density:.4f}")
            lines.append(f"- **Health:** {sg.graph_health}")
            lines.append("")

        if report.federated_memory:
            fm = report.federated_memory
            lines.append("## Federated Intelligence Memory")
            lines.append("")
            lines.append(f"- **Regions:** {len(fm.regions)}")
            lines.append(f"- **Tenants:** {fm.tenant_count}")
            lines.append(f"- **Status:** {fm.federation_status}")
            lines.append(f"- **Memory Entries:** {fm.total_memory_entries}")
            lines.append("")

        if report.reasoning_graph:
            rg = report.reasoning_graph
            lines.append("## Cross-Domain Reasoning Graph")
            lines.append("")
            lines.append(f"- **Domains:** {rg.domain_count}/4")
            lines.append(f"- **Reasoning Depth:** {rg.reasoning_depth}")
            lines.append(f"- **Coverage:** {rg.coverage_pct:.1f}%")
            lines.append(f"- **Status:** {rg.reasoning_status}")
            lines.append("")

        if report.ops_cognition_mesh:
            oc = report.ops_cognition_mesh
            lines.append("## Operational Cognition Mesh")
            lines.append("")
            lines.append(f"- **Active Services:** {oc.active_services}")
            lines.append(f"- **Connections:** {oc.real_time_connections}")
            lines.append(f"- **Latency:** {oc.latency_ms}ms")
            lines.append(f"- **Health:** {oc.mesh_health}")
            lines.append("")

        if report.strategic_link:
            sl = report.strategic_link
            lines.append("## Strategic Intelligence Link")
            lines.append("")
            lines.append(f"- **Business Units:** {len(sl.business_units)}")
            lines.append(f"- **Links:** {sl.link_count}")
            lines.append(f"- **Alignment:** {sl.alignment_score:.1f}%")
            lines.append(f"- **Status:** {sl.linkage_status}")
            lines.append("")

        if report.lineage_propagation:
            lp = report.lineage_propagation
            lines.append("## Semantic Lineage Propagation")
            lines.append("")
            lines.append(f"- **Source:** {lp.source_entity or 'N/A'}")
            lines.append(f"- **Targets:** {len(lp.target_entities)}")
            lines.append(f"- **Depth:** {lp.lineage_depth}")
            lines.append(f"- **Progress:** {lp.propagation_pct:.1f}%")
            lines.append(f"- **Status:** {lp.propagation_status}")
            lines.append("")

        if report.ontology_version:
            ov = report.ontology_version
            lines.append("## Ontology Version")
            lines.append("")
            lines.append(f"- **Version:** v{ov.semver}")
            lines.append(f"- **Breaking Changes:** {'Yes' if ov.breaking_changes else 'No'}")
            lines.append(f"- **Compatible:** {', '.join(ov.compatible_versions)}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: NeuralFabricReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.html"

        status_class = {
            "healthy": "status-healthy",
            "warning": "status-warning",
            "critical": "status-critical",
        }.get(report.overall_status, "")

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Neural Fabric Report: {report.report_id}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 900px; margin: 0 auto; padding: 2rem; color: #1a1a1a; }}
h1 {{ border-bottom: 2px solid #7c3aed; padding-bottom: 0.5rem; }}
h2 {{ color: #7c3aed; margin-top: 2rem; }}
table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
th, td {{ text-align: left; padding: 8px 12px; border-bottom: 1px solid #e5e7eb; }}
th {{ background: #f3f4f6; font-weight: 600; }}
.status-healthy {{ color: #059669; }}
.status-warning {{ color: #d97706; }}
.status-critical {{ color: #dc2626; }}
</style>
</head>
<body>
<h1>Neural Fabric Report: {report.report_id}</h1>
<p>Generated: {report.generated_at.isoformat()} | Version: {report.__version__}</p>
<p>Overall Status: <span class="{status_class}">{report.overall_status.upper()}</span></p>
"""
        if report.semantic_graph:
            sg = report.semantic_graph
            html += f"<h2>Enterprise Semantic Graph</h2>"
            html += f"<p>Nodes: {sg.total_nodes} | Edges: {sg.total_edges} | Health: {sg.graph_health}</p>"

        if report.reasoning_graph:
            rg = report.reasoning_graph
            html += f"<h2>Cross-Domain Reasoning</h2>"
            html += f"<p>Domains: {rg.domain_count}/4 | Coverage: {rg.coverage_pct:.1f}%</p>"

        if report.summary:
            html += f"<h2>Summary</h2><p>{report.summary}</p>"

        html += "</body></html>"

        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: NeuralFabricReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}_grafana.json"

        panels = []
        if report.semantic_graph:
            sg = report.semantic_graph
            panels.append({
                "title": "Semantic Density",
                "type": "gauge",
                "value": round(sg.semantic_density * 100, 2),
                "max": 100,
            })
            panels.append({
                "title": "Graph Nodes",
                "type": "gauge",
                "value": min(sg.total_nodes, 1000),
                "max": 100,
            })

        if report.federated_memory:
            fm = report.federated_memory
            panels.append({
                "title": "Federation Health",
                "type": "gauge",
                "value": 100.0 if fm.federation_status == "connected" else (50.0 if fm.federation_status == "partial" else 0.0),
                "max": 100,
            })

        if report.reasoning_graph:
            rg = report.reasoning_graph
            panels.append({
                "title": "Domain Coverage",
                "type": "gauge",
                "value": rg.coverage_pct,
                "max": 100,
            })

        if report.ops_cognition_mesh:
            oc = report.ops_cognition_mesh
            panels.append({
                "title": "Mesh Health",
                "type": "gauge",
                "value": 100.0 if oc.mesh_health == "healthy" else (50.0 if oc.mesh_health == "degraded" else 25.0),
                "max": 100,
            })

        if report.strategic_link:
            sl = report.strategic_link
            panels.append({
                "title": "Strategic Alignment",
                "type": "gauge",
                "value": sl.alignment_score,
                "max": 100,
            })

        if report.lineage_propagation:
            lp = report.lineage_propagation
            panels.append({
                "title": "Propagation Progress",
                "type": "gauge",
                "value": lp.propagation_pct,
                "max": 100,
            })

        dashboard = {
            "dashboard": {
                "title": f"Neural Fabric — {report.report_id}",
                "panels": panels,
            }
        }

        path.write_text(json.dumps(dashboard, indent=2), encoding="utf-8")
        return str(path)
