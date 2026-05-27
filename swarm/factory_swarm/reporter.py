from __future__ import annotations

import json
import os
from typing import Any

from .schemas import FactorySwarmReport


class FactorySwarmReporter:
    def __init__(self, output_dir: str) -> None:
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def _score_field(self, report: FactorySwarmReport, key: str) -> float:
        mapping: dict[str, Any] = {
            "federated_learning": report.federated_learning,
            "cross_factory_pattern": report.cross_factory_pattern,
            "federated_rca": report.federated_rca,
            "region_anomaly": report.region_anomaly,
            "reliability_optimization": report.reliability_optimization,
            "knowledge_graph": report.knowledge_graph,
            "factory_topology": report.factory_topology,
        }
        obj = mapping.get(key)
        if obj is None:
            return 0.0
        score_attrs: dict[str, str] = {
            "federated_learning": "round_accuracy",
            "cross_factory_pattern": "propagation_confidence",
            "federated_rca": "federated_confidence",
            "region_anomaly": "correlation_strength",
            "reliability_optimization": "swarm_reliability",
            "knowledge_graph": "graph_density",
            "factory_topology": "topology_stability",
        }
        attr = score_attrs.get(key, "")
        if attr and hasattr(obj, attr):
            return float(getattr(obj, attr))
        return 0.0

    def _hash_field(self, report: FactorySwarmReport, key: str) -> str:
        mapping: dict[str, Any] = {
            "federated_learning": report.federated_learning,
            "cross_factory_pattern": report.cross_factory_pattern,
            "federated_rca": report.federated_rca,
            "region_anomaly": report.region_anomaly,
            "reliability_optimization": report.reliability_optimization,
            "knowledge_graph": report.knowledge_graph,
            "factory_topology": report.factory_topology,
        }
        obj = mapping.get(key)
        if obj is None:
            return "N/A"
        hash_attrs: dict[str, str] = {
            "federated_learning": "learning_round_hash",
            "cross_factory_pattern": "pattern_hash",
            "federated_rca": "rca_hash",
            "region_anomaly": "correlation_hash",
            "reliability_optimization": "optimization_hash",
            "knowledge_graph": "graph_hash",
            "factory_topology": "topology_hash",
        }
        attr = hash_attrs.get(key, "")
        if attr and hasattr(obj, attr):
            return str(getattr(obj, attr) or "N/A")
        return "N/A"

    def export_json(self, report: FactorySwarmReport) -> str:
        filepath = os.path.join(self.output_dir, "factory_swarm_report.json")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(json.dumps(report.model_dump(mode="json"), indent=2, default=str))
        return filepath

    def export_markdown(self, report: FactorySwarmReport) -> str:
        filepath = os.path.join(self.output_dir, "factory_swarm_report.md")
        lines: list[str] = []
        lines.append(f"# Factory Swarm Report: {report.report_id}")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}  ")
        lines.append(f"**Overall Swarm Score:** {(report.overall_swarm_score if report else 0.0):.4f}  ")
        lines.append("")
        lines.append("## Summary")
        lines.append(report.summary)
        lines.append("")

        sections: list[tuple[str, str]] = [
            ("Federated Learning", "federated_learning"),
            ("Cross-Factory Pattern", "cross_factory_pattern"),
            ("Federated RCA", "federated_rca"),
            ("Regional Anomaly", "region_anomaly"),
            ("Reliability Optimization", "reliability_optimization"),
            ("Knowledge Graph", "knowledge_graph"),
            ("Factory Topology", "factory_topology"),
        ]
        for title, key in sections:
            obj = {
                "federated_learning": report.federated_learning,
                "cross_factory_pattern": report.cross_factory_pattern,
                "federated_rca": report.federated_rca,
                "region_anomaly": report.region_anomaly,
                "reliability_optimization": report.reliability_optimization,
                "knowledge_graph": report.knowledge_graph,
                "factory_topology": report.factory_topology,
            }[key]
            lines.append(f"## {title}")
            if obj is not None:
                score = self._score_field(report, key)
                hval = self._hash_field(report, key)
                lines.append(f"- **Score:** {score:.4f}")
                lines.append(f"- **Hash:** {hval}")
                for field_name in obj.model_fields:
                    if field_name in ("__version__",):
                        continue
                    val = getattr(obj, field_name)
                    lines.append(f"- **{field_name}:** {val}")
            else:
                lines.append("- No data")
            lines.append("")

        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def export_html(self, report: FactorySwarmReport) -> str:
        filepath = os.path.join(self.output_dir, "factory_swarm_report.html")
        fl = report.federated_learning
        cp = report.cross_factory_pattern
        fr = report.federated_rca
        ra = report.region_anomaly
        sr = report.reliability_optimization
        sk = report.knowledge_graph
        fn = report.factory_topology

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Factory Swarm Report -- {report.report_id}</title>
    <style>
        body {{ font-family: system-ui, sans-serif; margin: 2rem; background: #f5f5f5; }}
        h1 {{ color: #1a1a2e; }}
        .card {{ background: white; border-radius: 8px; padding: 1.5rem; margin: 1rem 0; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }}
        .score {{ font-size: 2rem; font-weight: bold; color: #0f3460; }}
        .overall {{ font-size: 3rem; font-weight: bold; color: #16213e; text-align: center; }}
        .metric {{ margin: 0.5rem 0; }}
        .label {{ color: #666; font-size: 0.85rem; }}
    </style>
</head>
<body>
    <h1>Factory Swarm Report</h1>
    <p>Report ID: {report.report_id}</p>
    <p>Generated: {report.generated_at.isoformat()}</p>

    <div class="card" style="text-align:center">
        <div class="label">Overall Swarm Score</div>
        <div class="overall">{(report.overall_swarm_score if report else 0.0):.2f}</div>
    </div>

    <div class="card">
        <h2>Federated Learning</h2>
        <div class="score">{(fl.round_accuracy if fl else 0.0):.2f}</div>
        <div class="metric">Factories: {(fl.factory_count if fl else 0)}</div>
        <div class="metric">Updates: {(len(fl.model_updates) if fl else 0)}</div>
        <div class="metric">Method: {(fl.aggregation_method if fl else 'N/A')}</div>
        <div class="metric">Privacy Budget: {(fl.privacy_budget if fl else 0.0):.4f}</div>
        <div class="metric">Hash: {(fl.learning_round_hash if fl else 'N/A')}</div>
    </div>

    <div class="card">
        <h2>Cross-Factory Pattern Propagation</h2>
        <div class="score">{(cp.propagation_confidence if cp else 0.0):.2f}</div>
        <div class="metric">Sources: {(', '.join(cp.source_factories) if cp and cp.source_factories else 'None')}</div>
        <div class="metric">Targets: {(', '.join(cp.target_factories) if cp and cp.target_factories else 'None')}</div>
        <div class="metric">Signature: {(cp.pattern_signature if cp else 'N/A')}</div>
        <div class="metric">Hash: {(cp.pattern_hash if cp else 'N/A')}</div>
    </div>

    <div class="card">
        <h2>Federated RCA</h2>
        <div class="score">{(fr.federated_confidence if fr else 0.0):.2f}</div>
        <div class="metric">Factories: {(', '.join(fr.contributing_factories) if fr and fr.contributing_factories else 'None')}</div>
        <div class="metric">Candidates: {(', '.join(fr.root_cause_candidates) if fr and fr.root_cause_candidates else 'None')}</div>
        <div class="metric">Convergence: {(fr.rca_convergence if fr else 0.0):.4f}</div>
        <div class="metric">Hash: {(fr.rca_hash if fr else 'N/A')}</div>
    </div>

    <div class="card">
        <h2>Regional Anomaly Correlation</h2>
        <div class="score">{(ra.correlation_strength if ra else 0.0):.2f}</div>
        <div class="metric">Region: {(ra.region if ra else 'N/A')}</div>
        <div class="metric">Factories: {(', '.join(ra.factories_in_region) if ra and ra.factories_in_region else 'None')}</div>
        <div class="metric">Types: {(', '.join(ra.anomaly_types) if ra and ra.anomaly_types else 'None')}</div>
        <div class="metric">Significance: {(ra.significance_level if ra else 0.0):.4f}</div>
        <div class="metric">Hash: {(ra.correlation_hash if ra else 'N/A')}</div>
    </div>

    <div class="card">
        <h2>Reliability Optimization</h2>
        <div class="score">{(sr.swarm_reliability if sr else 0.0):.2f}</div>
        <div class="metric">Gain: {(sr.optimization_gain if sr else 0.0):.4f}</div>
        <div class="metric">Hash: {(sr.optimization_hash if sr else 'N/A')}</div>
    </div>

    <div class="card">
        <h2>Knowledge Graph</h2>
        <div class="score">{(sk.graph_density if sk else 0.0):.2f}</div>
        <div class="metric">Nodes: {(len(sk.nodes) if sk else 0)}</div>
        <div class="metric">Edges: {(len(sk.edges) if sk else 0)}</div>
        <div class="metric">Coverage: {(sk.knowledge_coverage if sk else 0.0):.4f}</div>
        <div class="metric">Hash: {(sk.graph_hash if sk else 'N/A')}</div>
    </div>

    <div class="card">
        <h2>Factory Topology</h2>
        <div class="score">{(fn.topology_stability if fn else 0.0):.2f}</div>
        <div class="metric">Nodes: {(len(fn.factory_nodes) if fn else 0)}</div>
        <div class="metric">Links: {(len(fn.neighbor_links) if fn else 0)}</div>
        <div class="metric">Latency: {(fn.communication_latency if fn else 0.0):.4f}</div>
        <div class="metric">Hash: {(fn.topology_hash if fn else 'N/A')}</div>
    </div>

    <div class="card">
        <h2>Summary</h2>
        <p>{report.summary}</p>
    </div>
</body>
</html>"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
        return filepath

    def export_grafana(self, report: FactorySwarmReport) -> str:
        filepath = os.path.join(self.output_dir, "factory_swarm_grafana.json")

        panels: list[dict[str, Any]] = [
            {
                "title": "Federated Learning Accuracy",
                "type": "gauge",
                "value": round(self._score_field(report, "federated_learning"), 4),
                "max": 100,
            },
            {
                "title": "Pattern Propagation Confidence",
                "type": "gauge",
                "value": round(self._score_field(report, "cross_factory_pattern"), 4),
                "max": 100,
            },
            {
                "title": "Federated RCA Confidence",
                "type": "gauge",
                "value": round(self._score_field(report, "federated_rca"), 4),
                "max": 100,
            },
            {
                "title": "Regional Anomaly Correlation",
                "type": "gauge",
                "value": round(self._score_field(report, "region_anomaly"), 4),
                "max": 100,
            },
            {
                "title": "Swarm Reliability",
                "type": "gauge",
                "value": round(self._score_field(report, "reliability_optimization"), 4),
                "max": 100,
            },
            {
                "title": "Knowledge Graph Density",
                "type": "gauge",
                "value": round(self._score_field(report, "knowledge_graph"), 4),
                "max": 100,
            },
            {
                "title": "Topology Stability",
                "type": "gauge",
                "value": round(self._score_field(report, "factory_topology"), 4),
                "max": 100,
            },
            {
                "title": "Overall Swarm Score",
                "type": "gauge",
                "value": round(report.overall_swarm_score, 4),
                "max": 100,
            },
        ]

        dashboard: dict[str, Any] = {
            "dashboard": {
                "title": "Factory Swarm Intelligence Dashboard",
                "panels": panels,
            }
        }

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(json.dumps(dashboard, indent=2, default=str))
        return filepath
