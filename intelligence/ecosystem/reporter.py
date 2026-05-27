"""Intelligence Ecosystem Reporter — multi-format export capabilities."""

from __future__ import annotations

import json
from datetime import datetime
from typing import Any

from .schemas import IntelligenceEcosystemReport


class IntelligenceEcosystemReporter:
    """Reporter for exporting intelligence ecosystem reports in multiple formats."""

    def export_json(self, report: IntelligenceEcosystemReport) -> str:
        """Export report as JSON string.

        Args:
            report: The IntelligenceEcosystemReport to export.

        Returns:
            JSON-formatted string.
        """
        return json.dumps(report.model_dump(mode="json"), indent=2, default=str)

    def export_markdown(self, report: IntelligenceEcosystemReport) -> str:
        """Export report as Markdown formatted string.

        Args:
            report: The IntelligenceEcosystemReport to export.

        Returns:
            Markdown-formatted string.
        """
        lines = [
            f"# Intelligence Ecosystem Report",
            f"",
            f"**Report ID:** `{report.report_id}`",
            f"**Generated At:** {report.generated_at.isoformat()}",
            f"**Overall Ecosystem Score:** {report.overall_ecosystem_score:.4f}",
            f"",
            f"## Summary",
            f"",
            f"{report.summary}",
            f"",
            f"## Federated Ecology",
            f"",
            f"- Ecology ID: `{report.ecology.ecology_id}`",
            f"- Federated Entities: {report.ecology.federated_entities}",
            f"- Intelligence Diversity Index: {report.ecology.intelligence_diversity_index:.4f}",
            f"- Cross-Entity Flow Rate: {report.ecology.cross_entity_flow_rate:.4f}",
            f"- Ecological Health: {report.ecology.ecological_health:.4f}",
            f"- Tenant Isolation: {report.ecology.tenant_isolation_pct:.4f}",
            f"",
            f"## Cross-Enterprise Cognitions",
            f"",
        ]

        for i, cog in enumerate(report.cross_enterprise_cognitions, 1):
            lines.append(f"### Cognition {i}")
            lines.append(f"")
            lines.append(f"- ID: `{cog.cognition_id}`")
            lines.append(f"- Source: {cog.source_enterprise}")
            lines.append(f"- Target: {cog.target_enterprise}")
            lines.append(f"- Type: {cog.cognition_type}")
            lines.append(f"- Hash: `{cog.shared_intelligence_hash}`")
            lines.append(f"- Trust Score: {cog.propagation_trust_score:.4f}")
            lines.append(f"")

        lines.append("## Evolutions")
        lines.append("")
        for i, evo in enumerate(report.evolutions, 1):
            lines.append(f"### Evolution {i}")
            lines.append(f"")
            lines.append(f"- ID: `{evo.evolution_id}`")
            lines.append(f"- Base: {evo.base_capability}")
            lines.append(f"- Evolved: {evo.evolved_capability}")
            lines.append(f"- Rate: {evo.evolution_rate:.4f}")
            lines.append(f"- Fitness: {evo.fitness_score:.4f}")
            lines.append(f"- Generations: {evo.generation_count}")
            lines.append(f"- Mutation: {evo.mutation_signature}")
            lines.append(f"")

        lines.append("## Equilibria")
        lines.append("")
        for i, eqb in enumerate(report.equilibria, 1):
            lines.append(f"### Equilibrium {i}")
            lines.append(f"")
            lines.append(f"- ID: `{eqb.equilibrium_id}`")
            lines.append(f"- Size: {eqb.ecosystem_size}")
            lines.append(f"- Score: {eqb.equilibrium_score:.4f}")
            lines.append(f"- Perturbations: {eqb.perturbation_count}")
            lines.append(f"- Recovery Time: {eqb.recovery_time_ms:.2f}ms")
            lines.append(f"- Stability Margin: {eqb.stability_margin:.4f}")
            lines.append(f"")

        lines.append("## Biodiversity")
        lines.append("")
        for i, bio in enumerate(report.biodiversities, 1):
            lines.append(f"### Biodiversity {i}")
            lines.append(f"")
            lines.append(f"- ID: `{bio.biodiversity_id}`")
            lines.append(f"- Domains: {', '.join(bio.knowledge_domains) if bio.knowledge_domains else '(none)'}")
            lines.append(f"- Index: {bio.biodiversity_index:.4f}")
            lines.append(f"- At-Risk: {', '.join(bio.at_risk_domains) if bio.at_risk_domains else '(none)'}")
            lines.append(f"")

        lines.append("## Entropies")
        lines.append("")
        for i, ent in enumerate(report.entropies, 1):
            lines.append(f"### Entropy {i}")
            lines.append(f"")
            lines.append(f"- ID: `{ent.entropy_id}`")
            lines.append(f"- Level: {ent.entropy_level:.4f}")
            lines.append(f"- Trend: {ent.entropy_trend}")
            lines.append(f"- Factors: {', '.join(ent.contributing_factors) if ent.contributing_factors else '(none)'}")
            lines.append(f"- Mitigations: {', '.join(ent.mitigation_actions) if ent.mitigation_actions else '(none)'}")
            lines.append(f"- Monitored At: {ent.monitored_at.isoformat()}")
            lines.append(f"")

        lines.append("## Coordinations")
        lines.append("")
        for i, crd in enumerate(report.coordinations, 1):
            lines.append(f"### Coordination {i}")
            lines.append(f"")
            lines.append(f"- ID: `{crd.coordination_id}`")
            lines.append(f"- Entities: {crd.coordinating_entities}")
            lines.append(f"- Protocol: {crd.coordination_protocol}")
            lines.append(f"- Sync Latency: {crd.sync_latency_ms:.2f}ms")
            lines.append(f"- Health: {crd.coordination_health:.4f}")
            lines.append(f"- Conflict Resolution: {crd.conflict_resolution_rate:.4f}")
            lines.append(f"")

        return "\n".join(lines)

    def export_html(self, report: IntelligenceEcosystemReport) -> str:
        """Export report as an HTML document.

        Args:
            report: The IntelligenceEcosystemReport to export.

        Returns:
            HTML-formatted string.
        """
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Intelligence Ecosystem Report</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; color: #333; }}
        h1 {{ color: #1a365d; border-bottom: 3px solid #3182ce; padding-bottom: 10px; }}
        h2 {{ color: #2d3748; margin-top: 30px; }}
        h3 {{ color: #4a5568; }}
        .meta {{ background: #edf2f7; padding: 15px; border-radius: 8px; margin-bottom: 20px; }}
        .score {{ font-size: 1.2em; font-weight: bold; color: #2f855a; }}
        .section {{ background: #f7fafc; padding: 15px; border-radius: 8px; margin: 10px 0; }}
        ul {{ list-style-type: none; padding-left: 10px; }}
        li {{ padding: 4px 0; }}
        code {{ background: #e2e8f0; padding: 2px 6px; border-radius: 4px; font-size: 0.9em; }}
    </style>
</head>
<body>
    <h1>Intelligence Ecosystem Report</h1>
    <div class="meta">
        <p><strong>Report ID:</strong> <code>{report.report_id}</code></p>
        <p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>
        <p><strong>Overall Ecosystem Score:</strong> <span class="score">{report.overall_ecosystem_score:.4f}</span></p>
    </div>

    <h2>Summary</h2>
    <p>{report.summary}</p>

    <h2>Federated Ecology</h2>
    <div class="section">
        <ul>
            <li><strong>Ecology ID:</strong> <code>{report.ecology.ecology_id}</code></li>
            <li><strong>Federated Entities:</strong> {report.ecology.federated_entities}</li>
            <li><strong>Intelligence Diversity Index:</strong> {report.ecology.intelligence_diversity_index:.4f}</li>
            <li><strong>Cross-Entity Flow Rate:</strong> {report.ecology.cross_entity_flow_rate:.4f}</li>
            <li><strong>Ecological Health:</strong> {report.ecology.ecological_health:.4f}</li>
            <li><strong>Tenant Isolation:</strong> {report.ecology.tenant_isolation_pct:.4f}</li>
        </ul>
    </div>

    <h2>Cross-Enterprise Cognitions</h2>
"""
        for i, cog in enumerate(report.cross_enterprise_cognitions, 1):
            html += f"""    <div class="section">
        <h3>Cognition {i}</h3>
        <ul>
            <li><strong>ID:</strong> <code>{cog.cognition_id}</code></li>
            <li><strong>Source:</strong> {cog.source_enterprise}</li>
            <li><strong>Target:</strong> {cog.target_enterprise}</li>
            <li><strong>Type:</strong> {cog.cognition_type}</li>
            <li><strong>Hash:</strong> <code>{cog.shared_intelligence_hash}</code></li>
            <li><strong>Trust Score:</strong> {cog.propagation_trust_score:.4f}</li>
        </ul>
    </div>
"""

        html += """
    <h2>Evolutions</h2>
"""
        for i, evo in enumerate(report.evolutions, 1):
            html += f"""    <div class="section">
        <h3>Evolution {i}</h3>
        <ul>
            <li><strong>ID:</strong> <code>{evo.evolution_id}</code></li>
            <li><strong>Base:</strong> {evo.base_capability}</li>
            <li><strong>Evolved:</strong> {evo.evolved_capability}</li>
            <li><strong>Rate:</strong> {evo.evolution_rate:.4f}</li>
            <li><strong>Fitness:</strong> {evo.fitness_score:.4f}</li>
            <li><strong>Generations:</strong> {evo.generation_count}</li>
            <li><strong>Mutation:</strong> {evo.mutation_signature}</li>
        </ul>
    </div>
"""

        html += """
    <h2>Equilibria</h2>
"""
        for i, eqb in enumerate(report.equilibria, 1):
            html += f"""    <div class="section">
        <h3>Equilibrium {i}</h3>
        <ul>
            <li><strong>ID:</strong> <code>{eqb.equilibrium_id}</code></li>
            <li><strong>Size:</strong> {eqb.ecosystem_size}</li>
            <li><strong>Score:</strong> {eqb.equilibrium_score:.4f}</li>
            <li><strong>Perturbations:</strong> {eqb.perturbation_count}</li>
            <li><strong>Recovery Time:</strong> {eqb.recovery_time_ms:.2f}ms</li>
            <li><strong>Stability Margin:</strong> {eqb.stability_margin:.4f}</li>
        </ul>
    </div>
"""

        html += """
    <h2>Biodiversity</h2>
"""
        for i, bio in enumerate(report.biodiversities, 1):
            domains_str = ", ".join(bio.knowledge_domains) if bio.knowledge_domains else "(none)"
            at_risk_str = ", ".join(bio.at_risk_domains) if bio.at_risk_domains else "(none)"
            html += f"""    <div class="section">
        <h3>Biodiversity {i}</h3>
        <ul>
            <li><strong>ID:</strong> <code>{bio.biodiversity_id}</code></li>
            <li><strong>Domains:</strong> {domains_str}</li>
            <li><strong>Index:</strong> {bio.biodiversity_index:.4f}</li>
            <li><strong>At-Risk:</strong> {at_risk_str}</li>
        </ul>
    </div>
"""

        html += """
    <h2>Entropies</h2>
"""
        for i, ent in enumerate(report.entropies, 1):
            factors_str = ", ".join(ent.contributing_factors) if ent.contributing_factors else "(none)"
            mitigations_str = ", ".join(ent.mitigation_actions) if ent.mitigation_actions else "(none)"
            html += f"""    <div class="section">
        <h3>Entropy {i}</h3>
        <ul>
            <li><strong>ID:</strong> <code>{ent.entropy_id}</code></li>
            <li><strong>Level:</strong> {ent.entropy_level:.4f}</li>
            <li><strong>Trend:</strong> {ent.entropy_trend}</li>
            <li><strong>Factors:</strong> {factors_str}</li>
            <li><strong>Mitigations:</strong> {mitigations_str}</li>
            <li><strong>Monitored At:</strong> {ent.monitored_at.isoformat()}</li>
        </ul>
    </div>
"""

        html += """
    <h2>Coordinations</h2>
"""
        for i, crd in enumerate(report.coordinations, 1):
            html += f"""    <div class="section">
        <h3>Coordination {i}</h3>
        <ul>
            <li><strong>ID:</strong> <code>{crd.coordination_id}</code></li>
            <li><strong>Entities:</strong> {crd.coordinating_entities}</li>
            <li><strong>Protocol:</strong> {crd.coordination_protocol}</li>
            <li><strong>Sync Latency:</strong> {crd.sync_latency_ms:.2f}ms</li>
            <li><strong>Health:</strong> {crd.coordination_health:.4f}</li>
            <li><strong>Conflict Resolution:</strong> {crd.conflict_resolution_rate:.4f}</li>
        </ul>
    </div>
"""

        html += """
</body>
</html>
"""
        return html

    def export_grafana_json(self, report: IntelligenceEcosystemReport) -> str:
        """Export report metrics as Grafana-compatible JSON.

        Args:
            report: The IntelligenceEcosystemReport to extract metrics from.

        Returns:
            Grafana JSON dashboard / metrics string.
        """
        grafana_data = {
            "dashboard": {
                "title": "Intelligence Ecosystem Metrics",
                "panels": [
                    {
                        "title": "Overall Ecosystem Score",
                        "type": "gauge",
                        "value": report.overall_ecosystem_score,
                        "unit": "percent",
                    },
                    {
                        "title": "Ecological Health",
                        "type": "stat",
                        "value": report.ecology.ecological_health,
                    },
                    {
                        "title": "Federated Entities",
                        "type": "stat",
                        "value": report.ecology.federated_entities,
                    },
                    {
                        "title": "Intelligence Diversity Index",
                        "type": "gauge",
                        "value": report.ecology.intelligence_diversity_index,
                        "unit": "percent",
                    },
                    {
                        "title": "Cross-Entity Flow Rate",
                        "type": "stat",
                        "value": report.ecology.cross_entity_flow_rate,
                    },
                    {
                        "title": "Propagation Trust Score",
                        "type": "gauge",
                        "value": report.cross_enterprise_cognitions[0].propagation_trust_score
                        if report.cross_enterprise_cognitions
                        else 0.0,
                    },
                    {
                        "title": "Evolution Fitness Score",
                        "type": "gauge",
                        "value": report.evolutions[0].fitness_score
                        if report.evolutions
                        else 0.0,
                    },
                    {
                        "title": "Stability Margin",
                        "type": "gauge",
                        "value": report.equilibria[0].stability_margin
                        if report.equilibria
                        else 0.0,
                    },
                    {
                        "title": "Biodiversity Index",
                        "type": "gauge",
                        "value": report.biodiversities[0].biodiversity_index
                        if report.biodiversities
                        else 0.0,
                    },
                    {
                        "title": "Entropy Level",
                        "type": "gauge",
                        "value": report.entropies[0].entropy_level
                        if report.entropies
                        else 0.0,
                    },
                    {
                        "title": "Coordination Health",
                        "type": "gauge",
                        "value": report.coordinations[0].coordination_health
                        if report.coordinations
                        else 0.0,
                    },
                ],
            },
            "report_id": report.report_id,
            "generated_at": report.generated_at.isoformat(),
        }
        return json.dumps(grafana_data, indent=2, default=str)
