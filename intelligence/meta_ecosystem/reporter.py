"""Meta Ecosystem Reporter — multi-format export capabilities."""

from __future__ import annotations

import json
import os
from typing import Any

from .schemas import MetaEcosystemReport


class MetaEcosystemReporter:
    """Reporter for exporting meta ecosystem reports in multiple formats (JSON, Markdown, HTML)."""

    def export_json(self, report: MetaEcosystemReport) -> str:
        """Export report as JSON string.

        Args:
            report: The MetaEcosystemReport to export.

        Returns:
            JSON-formatted string.
        """
        return json.dumps(report.model_dump(mode="json"), indent=2, default=str)

    def export_markdown(self, report: MetaEcosystemReport) -> str:
        """Export report as Markdown formatted string.

        Args:
            report: The MetaEcosystemReport to export.

        Returns:
            Markdown-formatted string.
        """
        lines = [
            "# Meta Ecosystem Report",
            "",
            f"**Report ID:** `{report.report_id}`",
            f"**Generated At:** {report.generated_at.isoformat()}",
            f"**Overall Meta Ecosystem Score:** `{report.overall_meta_ecosystem_score:.4f}`",
            "",
            "## Summary",
            "",
            report.summary,
            "",
        ]

        if report.meta_intelligence is not None:
            mi = report.meta_intelligence
            lines.extend([
                "## Meta Intelligence Ecosystem",
                "",
                f"- Ecosystem ID: `{mi.ecosystem_id}`",
                f"- Connected Meta Intelligences: {mi.connected_meta_intelligences}",
                f"- Intelligence Diversity Index: {mi.intelligence_diversity_index:.4f}",
                f"- Ecosystem Complexity: {mi.ecosystem_complexity:.4f}",
                f"- Meta Ecosystem Health: {mi.meta_ecosystem_health:.4f}",
                "",
            ])

        if report.supra_cognition is not None:
            sc = report.supra_cognition
            civs = ", ".join(sc.participating_civilizations) if sc.participating_civilizations else "(none)"
            lines.extend([
                "## Supra-Civilization Cognition Exchange",
                "",
                f"- Exchange ID: `{sc.exchange_id}`",
                f"- Participating Civilizations: {civs}",
                f"- Cognitive Exchange Volume: {sc.cognitive_exchange_volume}",
                f"- Exchange Coherence: {sc.exchange_coherence:.4f}",
                f"- Cross-Civilization Insights: {sc.cross_civilization_insights}",
                "",
            ])

        if report.adaptive_transcendence is not None:
            at = report.adaptive_transcendence
            lines.extend([
                "## Adaptive Ecosystem Transcendence",
                "",
                f"- Transcendence ID: `{at.transcendence_id}`",
                f"- Adaptation Cycles: {at.adaptation_cycles}",
                f"- Transcendence Threshold: {at.transcendence_threshold:.4f}",
                f"- Adaptation Success Rate: {at.adaptation_success_rate:.4f}",
                f"- Transcendence Readiness: {at.transcendence_readiness:.4f}",
                "",
            ])

        if report.entropy_resistance is not None:
            er = report.entropy_resistance
            sources = ", ".join(er.entropy_sources) if er.entropy_sources else "(none)"
            strategies = ", ".join(er.resistance_strategies) if er.resistance_strategies else "(none)"
            lines.extend([
                "## Entropy Resistant Coordination",
                "",
                f"- Coordination ID: `{er.coordination_id}`",
                f"- Entropy Sources: {sources}",
                f"- Resistance Strategies: {strategies}",
                f"- Current Entropy Level: {er.current_entropy_level:.4f}",
                f"- Coordination Robustness: {er.coordination_robustness:.4f}",
                "",
            ])

        if report.biodiversity_preservation is not None:
            bp = report.biodiversity_preservation
            types = ", ".join(bp.intelligence_types) if bp.intelligence_types else "(none)"
            endangered = ", ".join(bp.endangered_types) if bp.endangered_types else "(none)"
            lines.extend([
                "## Intelligence Biodiversity Preservation",
                "",
                f"- Preservation ID: `{bp.preservation_id}`",
                f"- Intelligence Types: {types}",
                f"- Biodiversity Index: {bp.biodiversity_index:.4f}",
                f"- Endangered Types: {endangered}",
                f"- Preservation Effectiveness: {bp.preservation_effectiveness:.4f}",
                "",
            ])

        if report.continuum_balancing is not None:
            cb = report.continuum_balancing
            domains = ", ".join(cb.continuum_domains) if cb.continuum_domains else "(none)"
            lines.extend([
                "## Multi-Continuum Cognition Balancing",
                "",
                f"- Balancing ID: `{cb.balancing_id}`",
                f"- Continuum Domains: {domains}",
                f"- Cognition Load Distribution: {cb.cognition_load_distribution:.4f}",
                f"- Balancing Stability: {cb.balancing_stability:.4f}",
                f"- Cross-Continuum Harmony: {cb.cross_continuum_harmony:.4f}",
                "",
            ])

        if report.resilience_propagation is not None:
            rp = report.resilience_propagation
            targets = ", ".join(rp.propagation_targets) if rp.propagation_targets else "(none)"
            lines.extend([
                "## Resilient Ecosystem Propagation",
                "",
                f"- Propagation ID: `{rp.propagation_id}`",
                f"- Source Ecosystem: {rp.source_ecosystem}",
                f"- Propagation Targets: {targets}",
                f"- Resilience Transfer Rate: {rp.resilience_transfer_rate:.4f}",
                f"- Propagation Signature: `{rp.propagation_signature}`",
                "",
            ])

        return "\n".join(lines)

    def export_html(self, report: MetaEcosystemReport) -> str:
        """Export report as an HTML document.

        Args:
            report: The MetaEcosystemReport to export.

        Returns:
            HTML-formatted string.
        """
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Meta Ecosystem Report</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 40px; color: #333; }}
        h1 {{ color: #1a365d; border-bottom: 3px solid #3182ce; padding-bottom: 10px; }}
        h2 {{ color: #2d3748; margin-top: 30px; }}
        .meta {{ background: #edf2f7; padding: 15px; border-radius: 8px; margin-bottom: 20px; }}
        .score {{ font-size: 1.2em; font-weight: bold; color: #2f855a; }}
        .section {{ background: #f7fafc; padding: 15px; border-radius: 8px; margin: 10px 0; }}
        .section-na {{ background: #fff5f5; padding: 15px; border-radius: 8px; margin: 10px 0; color: #a0aec0; font-style: italic; }}
        ul {{ list-style-type: none; padding-left: 10px; }}
        li {{ padding: 4px 0; }}
        code {{ background: #e2e8f0; padding: 2px 6px; border-radius: 4px; font-size: 0.9em; }}
    </style>
</head>
<body>
    <h1>Meta Ecosystem Report</h1>
    <div class="meta">
        <p><strong>Report ID:</strong> <code>{report.report_id}</code></p>
        <p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>
        <p><strong>Overall Meta Ecosystem Score:</strong> <span class="score">{(report.overall_meta_ecosystem_score):.4f}</span></p>
    </div>

    <h2>Summary</h2>
    <p>{report.summary}</p>
"""

        # Meta Intelligence Ecosystem
        if report.meta_intelligence is not None:
            mi = report.meta_intelligence
            html += f"""    <h2>Meta Intelligence Ecosystem</h2>
    <div class="section">
        <ul>
            <li><strong>Ecosystem ID:</strong> <code>{mi.ecosystem_id}</code></li>
            <li><strong>Connected Meta Intelligences:</strong> {mi.connected_meta_intelligences}</li>
            <li><strong>Intelligence Diversity Index:</strong> {mi.intelligence_diversity_index:.4f}</li>
            <li><strong>Ecosystem Complexity:</strong> {mi.ecosystem_complexity:.4f}</li>
            <li><strong>Meta Ecosystem Health:</strong> {mi.meta_ecosystem_health:.4f}</li>
        </ul>
    </div>
"""
        else:
            html += """    <h2>Meta Intelligence Ecosystem</h2>
    <div class="section-na"><p>No data available.</p></div>
"""

        # Supra-Civilization Cognition Exchange
        if report.supra_cognition is not None:
            sc = report.supra_cognition
            civs = ", ".join(sc.participating_civilizations) if sc.participating_civilizations else "(none)"
            html += f"""    <h2>Supra-Civilization Cognition Exchange</h2>
    <div class="section">
        <ul>
            <li><strong>Exchange ID:</strong> <code>{sc.exchange_id}</code></li>
            <li><strong>Participating Civilizations:</strong> {civs}</li>
            <li><strong>Cognitive Exchange Volume:</strong> {sc.cognitive_exchange_volume}</li>
            <li><strong>Exchange Coherence:</strong> {sc.exchange_coherence:.4f}</li>
            <li><strong>Cross-Civilization Insights:</strong> {sc.cross_civilization_insights}</li>
        </ul>
    </div>
"""
        else:
            html += """    <h2>Supra-Civilization Cognition Exchange</h2>
    <div class="section-na"><p>No data available.</p></div>
"""

        # Adaptive Ecosystem Transcendence
        if report.adaptive_transcendence is not None:
            at_model = report.adaptive_transcendence
            html += f"""    <h2>Adaptive Ecosystem Transcendence</h2>
    <div class="section">
        <ul>
            <li><strong>Transcendence ID:</strong> <code>{at_model.transcendence_id}</code></li>
            <li><strong>Adaptation Cycles:</strong> {at_model.adaptation_cycles}</li>
            <li><strong>Transcendence Threshold:</strong> {at_model.transcendence_threshold:.4f}</li>
            <li><strong>Adaptation Success Rate:</strong> {at_model.adaptation_success_rate:.4f}</li>
            <li><strong>Transcendence Readiness:</strong> {at_model.transcendence_readiness:.4f}</li>
        </ul>
    </div>
"""
        else:
            html += """    <h2>Adaptive Ecosystem Transcendence</h2>
    <div class="section-na"><p>No data available.</p></div>
"""

        # Entropy Resistant Coordination
        if report.entropy_resistance is not None:
            er = report.entropy_resistance
            sources = ", ".join(er.entropy_sources) if er.entropy_sources else "(none)"
            strategies = ", ".join(er.resistance_strategies) if er.resistance_strategies else "(none)"
            html += f"""    <h2>Entropy Resistant Coordination</h2>
    <div class="section">
        <ul>
            <li><strong>Coordination ID:</strong> <code>{er.coordination_id}</code></li>
            <li><strong>Entropy Sources:</strong> {sources}</li>
            <li><strong>Resistance Strategies:</strong> {strategies}</li>
            <li><strong>Current Entropy Level:</strong> {er.current_entropy_level:.4f}</li>
            <li><strong>Coordination Robustness:</strong> {er.coordination_robustness:.4f}</li>
        </ul>
    </div>
"""
        else:
            html += """    <h2>Entropy Resistant Coordination</h2>
    <div class="section-na"><p>No data available.</p></div>
"""

        # Intelligence Biodiversity Preservation
        if report.biodiversity_preservation is not None:
            bp = report.biodiversity_preservation
            types = ", ".join(bp.intelligence_types) if bp.intelligence_types else "(none)"
            endangered = ", ".join(bp.endangered_types) if bp.endangered_types else "(none)"
            html += f"""    <h2>Intelligence Biodiversity Preservation</h2>
    <div class="section">
        <ul>
            <li><strong>Preservation ID:</strong> <code>{bp.preservation_id}</code></li>
            <li><strong>Intelligence Types:</strong> {types}</li>
            <li><strong>Biodiversity Index:</strong> {bp.biodiversity_index:.4f}</li>
            <li><strong>Endangered Types:</strong> {endangered}</li>
            <li><strong>Preservation Effectiveness:</strong> {bp.preservation_effectiveness:.4f}</li>
        </ul>
    </div>
"""
        else:
            html += """    <h2>Intelligence Biodiversity Preservation</h2>
    <div class="section-na"><p>No data available.</p></div>
"""

        # Multi-Continuum Cognition Balancing
        if report.continuum_balancing is not None:
            cb = report.continuum_balancing
            domains = ", ".join(cb.continuum_domains) if cb.continuum_domains else "(none)"
            html += f"""    <h2>Multi-Continuum Cognition Balancing</h2>
    <div class="section">
        <ul>
            <li><strong>Balancing ID:</strong> <code>{cb.balancing_id}</code></li>
            <li><strong>Continuum Domains:</strong> {domains}</li>
            <li><strong>Cognition Load Distribution:</strong> {cb.cognition_load_distribution:.4f}</li>
            <li><strong>Balancing Stability:</strong> {cb.balancing_stability:.4f}</li>
            <li><strong>Cross-Continuum Harmony:</strong> {cb.cross_continuum_harmony:.4f}</li>
        </ul>
    </div>
"""
        else:
            html += """    <h2>Multi-Continuum Cognition Balancing</h2>
    <div class="section-na"><p>No data available.</p></div>
"""

        # Resilient Ecosystem Propagation
        if report.resilience_propagation is not None:
            rp = report.resilience_propagation
            targets = ", ".join(rp.propagation_targets) if rp.propagation_targets else "(none)"
            html += f"""    <h2>Resilient Ecosystem Propagation</h2>
    <div class="section">
        <ul>
            <li><strong>Propagation ID:</strong> <code>{rp.propagation_id}</code></li>
            <li><strong>Source Ecosystem:</strong> {rp.source_ecosystem}</li>
            <li><strong>Propagation Targets:</strong> {targets}</li>
            <li><strong>Resilience Transfer Rate:</strong> {rp.resilience_transfer_rate:.4f}</li>
            <li><strong>Propagation Signature:</strong> <code>{rp.propagation_signature}</code></li>
        </ul>
    </div>
"""
        else:
            html += """    <h2>Resilient Ecosystem Propagation</h2>
    <div class="section-na"><p>No data available.</p></div>
"""

        html += """
</body>
</html>
"""
        return html
