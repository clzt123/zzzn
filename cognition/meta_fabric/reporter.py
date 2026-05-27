"""CMF reporter — Export engine for MetaFabricReport in multiple formats."""
from __future__ import annotations

import json
from typing import Any

from cognition.meta_fabric.schemas import MetaFabricReport


class MetaFabricReporter:
    """Exports MetaFabricReport to various formats: JSON, Markdown, HTML, Grafana JSON."""

    def export_json(self, report: MetaFabricReport, indent: int = 2) -> str:
        """Export the report as indented JSON string."""
        return json.dumps(report.model_dump(mode="json"), indent=indent, default=str)

    def export_markdown(self, report: MetaFabricReport) -> str:
        """Export the report as a Markdown-formatted string."""
        lines: list[str] = []
        lines.append(f"# MetaFabric Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Cognition Score:** {report.overall_cognition_score:.4f}")
        lines.append("")
        lines.append(f"## Summary")
        lines.append("")
        lines.append(report.summary)
        lines.append("")

        # Meta-Cognition Graph
        lines.append(f"## Meta-Cognition Graph ({report.meta_graph.graph_id})")
        lines.append("")
        lines.append(f"- **Nodes:** {len(report.meta_graph.nodes)}")
        lines.append(f"- **Edges:** {len(report.meta_graph.edges)}")
        lines.append(f"- **Recursion Depth:** {report.meta_graph.recursion_depth}")
        lines.append(f"- **Self-Referential Loops:** {report.meta_graph.self_referential_loops}")
        lines.append(f"- **Meta-Reasoning Score:** {report.meta_graph.meta_reasoning_score:.4f}")
        lines.append(f"- **Graph Density:** {report.meta_graph.graph_density:.4f}")
        lines.append("")

        # Topologies
        if report.topologies:
            lines.append(f"## Recursive Reasoning Topologies ({len(report.topologies)})")
            lines.append("")
            for t in report.topologies:
                lines.append(f"### {t.topology_id}")
                lines.append(f"- **Layers:** {t.reasoning_layers}")
                lines.append(f"- **Max Recursion Depth:** {t.max_recursion_depth}")
                lines.append(f"- **Stability:** {t.topology_stability:.4f}")
                lines.append(f"- **Cycle Detected:** {t.cycle_detected}")
                lines.append("")

        # Lineages
        if report.lineages:
            lines.append(f"## Intelligence Lineages ({len(report.lineages)})")
            lines.append("")
            for il in report.lineages:
                lines.append(f"### {il.lineage_id}")
                lines.append(f"- **Source:** {il.source_intelligence}")
                lines.append(f"- **Derived:** {', '.join(il.derived_intelligences) if il.derived_intelligences else 'none'}")
                lines.append(f"- **Hops:** {il.propagation_hops}")
                lines.append(f"- **Integrity:** {il.lineage_integrity_pct:.2f}%")
                lines.append(f"- **Hash:** `{il.lineage_hash[:16]}...`")
                lines.append("")

        # Adaptations
        if report.adaptations:
            lines.append(f"## Autonomous Adaptations ({len(report.adaptations)})")
            lines.append("")
            for a in report.adaptations:
                lines.append(f"### {a.adaptation_id}")
                lines.append(f"- **Stimulus:** {a.stimulus}")
                lines.append(f"- **Success:** {a.adaptation_success}")
                lines.append(f"- **Speed:** {a.adaptation_speed_ms:.4f} ms")
                lines.append(f"- **Signature:** `{a.adaptation_signature}`")
                lines.append("")

        # Memories
        if report.memories:
            lines.append(f"## Semantic Memories ({len(report.memories)})")
            lines.append("")
            for m in report.memories:
                lines.append(f"### {m.memory_id}")
                lines.append(f"- **Type:** {m.memory_type}")
                lines.append(f"- **Tier:** {m.storage_tier}")
                lines.append(f"- **Integrity:** {m.memory_integrity:.2f}%")
                lines.append(f"- **Latency:** {m.retrieval_latency_ms:.4f} ms")
                lines.append(f"- **Hash:** `{m.content_snapshot_hash[:16]}...`")
                lines.append("")

        # Syntheses
        if report.syntheses:
            lines.append(f"## Multi-Domain Syntheses ({len(report.syntheses)})")
            lines.append("")
            for s in report.syntheses:
                lines.append(f"### {s.synthesis_id}")
                lines.append(f"- **Domains:** {', '.join(s.source_domains) if s.source_domains else 'none'}")
                lines.append(f"- **Insight:** {s.synthesized_insight[:100]}")
                lines.append(f"- **Confidence:** {s.synthesis_confidence:.4f}")
                lines.append(f"- **Cross-Domain Links:** {s.cross_domain_links}")
                lines.append("")

        # Long-Horizon Cognitions
        if report.long_horizon_cognitions:
            lines.append(f"## Long-Horizon Cognitions ({len(report.long_horizon_cognitions)})")
            lines.append("")
            for h in report.long_horizon_cognitions:
                lines.append(f"### {h.cognition_id}")
                lines.append(f"- **Horizon:** {h.forecast_horizon_days} days")
                lines.append(f"- **Scenarios:** {len(h.projected_scenarios)}")
                lines.append(f"- **Stability:** {h.long_term_stability:.4f}")
                lines.append("")

        return "\n".join(lines)

    def export_html(self, report: MetaFabricReport) -> str:
        """Export the report as a self-contained HTML document."""
        parts: list[str] = []
        parts.append("<!DOCTYPE html>")
        parts.append('<html lang="en">')
        parts.append("<head>")
        parts.append('<meta charset="UTF-8">')
        parts.append(f"<title>MetaFabric Report: {report.report_id}</title>")
        parts.append("<style>")
        parts.append("body { font-family: -apple-system, sans-serif; max-width: 960px; margin: 0 auto; padding: 2rem; background: #0d1117; color: #c9d1d9; }")
        parts.append("h1 { color: #58a6ff; border-bottom: 1px solid #30363d; padding-bottom: 0.5rem; }")
        parts.append("h2 { color: #79c0ff; margin-top: 2rem; }")
        parts.append("h3 { color: #a5d6ff; }")
        parts.append("table { border-collapse: collapse; width: 100%; margin: 1rem 0; }")
        parts.append("th, td { border: 1px solid #30363d; padding: 0.5rem; text-align: left; }")
        parts.append("th { background: #161b22; }")
        parts.append(".score { font-size: 1.5rem; font-weight: bold; color: #3fb950; }")
        parts.append("code { background: #161b22; padding: 0.2em 0.4em; border-radius: 3px; }")
        parts.append("</style>")
        parts.append("</head>")
        parts.append("<body>")

        parts.append(f"<h1>MetaFabric Report: {report.report_id}</h1>")
        parts.append(f"<p><strong>Generated:</strong> {report.generated_at.isoformat()}</p>")
        parts.append(f'<p class="score">Overall Cognition Score: {report.overall_cognition_score:.4f}</p>')
        parts.append(f"<h2>Summary</h2><p>{report.summary}</p>")

        # Meta-Graph
        g = report.meta_graph
        parts.append(f"<h2>Meta-Cognition Graph</h2>")
        parts.append("<table>")
        parts.append(f"<tr><th>Graph ID</th><td>{g.graph_id}</td></tr>")
        parts.append(f"<tr><th>Nodes</th><td>{len(g.nodes)}</td></tr>")
        parts.append(f"<tr><th>Edges</th><td>{len(g.edges)}</td></tr>")
        parts.append(f"<tr><th>Recursion Depth</th><td>{g.recursion_depth}</td></tr>")
        parts.append(f"<tr><th>Self-Referential Loops</th><td>{g.self_referential_loops}</td></tr>")
        parts.append(f"<tr><th>Meta-Reasoning Score</th><td>{g.meta_reasoning_score:.4f}</td></tr>")
        parts.append(f"<tr><th>Graph Density</th><td>{g.graph_density:.4f}</td></tr>")
        parts.append("</table>")

        # Component tables
        def _list_table(title: str, items: list[dict[str, Any]], columns: list[str]) -> str:
            buf: list[str] = []
            buf.append(f"<h2>{title} ({len(items)})</h2>")
            if items:
                buf.append("<table><tr>")
                for c in columns:
                    buf.append(f"<th>{c}</th>")
                buf.append("</tr>")
                for item in items:
                    buf.append("<tr>")
                    for c in columns:
                        val = item.get(c, "")
                        buf.append(f"<td>{val}</td>")
                    buf.append("</tr>")
                buf.append("</table>")
            return "\n".join(buf)

        if report.topologies:
            topo_items = [
                {"ID": t.topology_id, "Layers": str(t.reasoning_layers), "Max Depth": str(t.max_recursion_depth), "Stability": f"{t.topology_stability:.4f}", "Cycle": str(t.cycle_detected)}
                for t in report.topologies
            ]
            parts.append(_list_table("Recursive Reasoning Topologies", topo_items, ["ID", "Layers", "Max Depth", "Stability", "Cycle"]))

        if report.lineages:
            lin_items = [
                {"ID": il.lineage_id, "Source": il.source_intelligence[:40], "Hops": str(il.propagation_hops), "Integrity": f"{il.lineage_integrity_pct:.2f}%"}
                for il in report.lineages
            ]
            parts.append(_list_table("Intelligence Lineages", lin_items, ["ID", "Source", "Hops", "Integrity"]))

        if report.adaptations:
            ad_items = [
                {"ID": a.adaptation_id, "Stimulus": a.stimulus[:40], "Success": str(a.adaptation_success), "Speed (ms)": f"{a.adaptation_speed_ms:.4f}"}
                for a in report.adaptations
            ]
            parts.append(_list_table("Autonomous Adaptations", ad_items, ["ID", "Stimulus", "Success", "Speed (ms)"]))

        if report.memories:
            mem_items = [
                {"ID": m.memory_id, "Type": m.memory_type, "Tier": m.storage_tier, "Integrity": f"{m.memory_integrity:.2f}%"}
                for m in report.memories
            ]
            parts.append(_list_table("Semantic Memories", mem_items, ["ID", "Type", "Tier", "Integrity"]))

        if report.syntheses:
            syn_items = [
                {"ID": s.synthesis_id, "Domains": ", ".join(s.source_domains)[:60], "Confidence": f"{s.synthesis_confidence:.4f}", "Links": str(s.cross_domain_links)}
                for s in report.syntheses
            ]
            parts.append(_list_table("Multi-Domain Syntheses", syn_items, ["ID", "Domains", "Confidence", "Links"]))

        if report.long_horizon_cognitions:
            lh_items = [
                {"ID": lh.cognition_id, "Horizon (days)": str(lh.forecast_horizon_days), "Scenarios": str(len(lh.projected_scenarios)), "Stability": f"{lh.long_term_stability:.4f}"}
                for lh in report.long_horizon_cognitions
            ]
            parts.append(_list_table("Long-Horizon Cognitions", lh_items, ["ID", "Horizon (days)", "Scenarios", "Stability"]))

        parts.append("</body></html>")
        return "\n".join(parts)

    def export_grafana_json(self, report: MetaFabricReport) -> str:
        """Export the report as a Grafana-friendly JSON dashboard structure."""
        now_ts = int(report.generated_at.timestamp() * 1000)

        panels: list[dict[str, Any]] = []
        panel_id = 1

        # Meta-Reasoning Score gauge
        panels.append({
            "id": panel_id,
            "title": "Meta-Reasoning Score",
            "type": "gauge",
            "gridPos": {"x": 0, "y": 0, "w": 8, "h": 6},
            "targets": [{"target": str(report.meta_graph.meta_reasoning_score)}],
        })
        panel_id += 1

        # Graph density
        panels.append({
            "id": panel_id,
            "title": "Graph Density",
            "type": "stat",
            "gridPos": {"x": 8, "y": 0, "w": 4, "h": 6},
            "targets": [{"target": str(report.meta_graph.graph_density)}],
        })
        panel_id += 1

        # Topology stability chart
        if report.topologies:
            stability_values = [t.topology_stability for t in report.topologies]
            panels.append({
                "id": panel_id,
                "title": "Topology Stability",
                "type": "timeseries",
                "gridPos": {"x": 0, "y": 6, "w": 12, "h": 6},
                "targets": [{"datapoints": [[v, now_ts] for v in stability_values]}],
            })
            panel_id += 1

        # Overall cognition score
        panels.append({
            "id": panel_id,
            "title": "Overall Cognition Score",
            "type": "gauge",
            "gridPos": {"x": 12, "y": 0, "w": 12, "h": 6},
            "targets": [{"target": str(report.overall_cognition_score)}],
        })
        panel_id += 1

        # Counts as a bar chart
        counts_data = [
            ("Nodes", len(report.meta_graph.nodes)),
            ("Edges", len(report.meta_graph.edges)),
            ("Topologies", len(report.topologies)),
            ("Lineages", len(report.lineages)),
            ("Adaptations", len(report.adaptations)),
            ("Memories", len(report.memories)),
            ("Syntheses", len(report.syntheses)),
            ("Horizons", len(report.long_horizon_cognitions)),
        ]
        panels.append({
            "id": panel_id,
            "title": "Component Counts",
            "type": "bargauge",
            "gridPos": {"x": 0, "y": 12, "w": 12, "h": 6},
            "targets": [{"datapoints": [[v, now_ts] for _, v in counts_data]}],
        })

        dashboard = {
            "title": f"MetaFabric Dashboard: {report.report_id}",
            "tags": ["meta-fabric", "cognition", "auto-generated"],
            "time": {"from": "now-1h", "to": "now"},
            "panels": panels,
            "schemaVersion": 27,
        }

        return json.dumps(dashboard, indent=2, default=str)
