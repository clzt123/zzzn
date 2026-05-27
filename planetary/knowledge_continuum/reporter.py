from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any

from planetary.knowledge_continuum.schemas import PlanetaryKnowledgeReport


class PlanetaryKnowledgeReporter:
    """Exports PlanetaryKnowledgeReport in JSON, Markdown, HTML, and Grafana formats.

    Creates the output directory if it does not exist, then writes report
    representations for different consumption contexts:
      - JSON: machine-readable, full structured data
      - Markdown: human-readable report with tables
      - HTML: styled standalone report page
      - Grafana: dashboard JSON with gauge panels
    """

    def __init__(self, output_dir: str) -> None:
        self._output_dir = output_dir

    def export_json(self, report: PlanetaryKnowledgeReport, filename: str | None = None) -> str:
        path = self._ensure_dir(filename or "planetary_knowledge_report.json")
        data = report.model_dump(mode="json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str, ensure_ascii=False)
        return path

    def export_markdown(self, report: PlanetaryKnowledgeReport, filename: str | None = None) -> str:
        path = self._ensure_dir(filename or "planetary_knowledge_report.md")
        md = self._render_markdown(report)
        with open(path, "w", encoding="utf-8") as f:
            f.write(md)
        return path

    def export_html(self, report: PlanetaryKnowledgeReport, filename: str | None = None) -> str:
        path = self._ensure_dir(filename or "planetary_knowledge_report.html")
        html = self._render_html(report)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        return path

    def export_grafana(self, report: PlanetaryKnowledgeReport, filename: str | None = None) -> str:
        path = self._ensure_dir(filename or "planetary_knowledge_grafana.json")
        dashboard = self._render_grafana(report)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(dashboard, f, indent=2, default=str, ensure_ascii=False)
        return path

    def _ensure_dir(self, filename: str) -> str:
        os.makedirs(self._output_dir, exist_ok=True)
        return os.path.join(self._output_dir, filename)

    def _render_markdown(self, report: PlanetaryKnowledgeReport) -> str:
        lines: list[str] = []
        lines.append("# Planetary Knowledge Continuum Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}  ")
        ts = report.generated_at.strftime("%Y-%m-%d %H:%M:%S UTC") if report.generated_at else "N/A"
        lines.append(f"**Generated At:** {ts}  ")
        lines.append(f"**Overall Planetary Knowledge Score:** {report.overall_planetary_knowledge_score:.4f}  ")
        lines.append("")
        lines.append(report.summary)
        lines.append("")

        if report.continuum_segment:
            cs = report.continuum_segment
            lines.append("## Global Knowledge Continuum Segment")
            lines.append("")
            lines.append(f"- **Segment ID:** {cs.segment_id}")
            lines.append(f"- **Domain:** {cs.knowledge_domain}")
            lines.append(f"- **Period:** {cs.time_period_start} to {cs.time_period_end}")
            lines.append(f"- **Coverage:** {cs.segment_coverage:.4f}")
            lines.append(f"- **Hash:** {cs.segment_hash}")
            if cs.key_insights:
                lines.append(f"- **Insights:** {', '.join(cs.key_insights)}")
            if cs.contributing_regions:
                lines.append(f"- **Regions:** {', '.join(cs.contributing_regions)}")
            lines.append("")

        if report.semantic_evolution:
            se = report.semantic_evolution
            lines.append("## Federated Semantic Evolution")
            lines.append("")
            lines.append(f"- **Evolution ID:** {se.evolution_id}")
            lines.append(f"- **Domain:** {se.semantic_domain}")
            lines.append(f"- **Round:** {se.evolution_round}")
            lines.append(f"- **Drift Detected:** {se.semantic_drift_detected}")
            lines.append(f"- **Drift Magnitude:** {se.drift_magnitude:.4f}")
            lines.append(f"- **Convergence Score:** {se.convergence_score:.4f}")
            lines.append(f"- **Ontology Version:** {se.merged_ontology_version}")
            lines.append(f"- **Hash:** {se.evolution_hash}")
            if se.participating_federations:
                lines.append(f"- **Federations:** {', '.join(se.participating_federations)}")
            lines.append("")

        if report.multilingual_fusion:
            mf = report.multilingual_fusion
            lines.append("## Multilingual Industrial Knowledge Fusion")
            lines.append("")
            lines.append(f"- **Fusion ID:** {mf.fusion_id}")
            lines.append(f"- **Target Language:** {mf.target_language}")
            lines.append(f"- **Translation Accuracy:** {mf.translation_accuracy:.4f}")
            lines.append(f"- **Semantic Preservation:** {mf.semantic_preservation_score:.4f}")
            lines.append(f"- **Entity Resolution:** {mf.cross_lingual_entity_resolution:.4f}")
            lines.append(f"- **Hash:** {mf.fusion_hash}")
            if mf.source_languages:
                lines.append(f"- **Source Languages:** {', '.join(mf.source_languages)}")
            if mf.knowledge_domains:
                lines.append(f"- **Domains:** {', '.join(mf.knowledge_domains)}")
            if mf.fused_knowledge_artifacts:
                lines.append(f"- **Artifacts:** {', '.join(mf.fused_knowledge_artifacts)}")
            lines.append("")

        if report.knowledge_fidelity:
            kf = report.knowledge_fidelity
            lines.append("## Long-Horizon Knowledge Fidelity")
            lines.append("")
            lines.append(f"- **Fidelity ID:** {kf.fidelity_id}")
            lines.append(f"- **Origin Date:** {kf.knowledge_origin_date}")
            lines.append(f"- **Fidelity Score:** {kf.fidelity_score:.4f}")
            lines.append(f"- **Information Loss Rate:** {kf.information_loss_rate:.4f}")
            lines.append(f"- **Preservation Method:** {kf.preservation_method}")
            lines.append(f"- **Transmission Generations:** {kf.transmission_generations}")
            lines.append(f"- **Corruption Detected:** {kf.corruption_detected}")
            lines.append(f"- **Hash:** {kf.fidelity_hash}")
            if kf.verification_sources:
                lines.append(f"- **Verification Sources:** {', '.join(kf.verification_sources)}")
            lines.append("")

        if report.global_causal:
            gc = report.global_causal
            lines.append("## Global Causal Graph")
            lines.append("")
            lines.append(f"- **Graph ID:** {gc.graph_id}")
            lines.append(f"- **Causal Edges:** {gc.causal_edges_count}")
            lines.append(f"- **Strength Mean:** {gc.causal_strength_mean:.4f}")
            lines.append(f"- **Completeness:** {gc.graph_completeness:.4f}")
            lines.append(f"- **Verified Edges:** {gc.verified_edges_pct:.4f}")
            lines.append(f"- **Hash:** {gc.graph_hash}")
            if gc.root_cause_nodes:
                lines.append(f"- **Root Causes:** {', '.join(gc.root_cause_nodes)}")
            if gc.effect_nodes:
                lines.append(f"- **Effects:** {', '.join(gc.effect_nodes)}")
            if gc.confounding_factors:
                lines.append(f"- **Confounders:** {', '.join(gc.confounding_factors)}")
            lines.append("")

        if report.cross_cultural:
            cc = report.cross_cultural
            lines.append("## Cross-Cultural Knowledge Bridge")
            lines.append("")
            lines.append(f"- **Bridge ID:** {cc.bridge_id}")
            lines.append(f"- **Culture A:** {cc.culture_a}")
            lines.append(f"- **Culture B:** {cc.culture_b}")
            lines.append(f"- **Translation Equivalence:** {cc.translation_equivalence_score:.4f}")
            lines.append(f"- **Context Preservation:** {cc.cultural_context_preservation:.4f}")
            lines.append(f"- **Bridging Artifacts:** {cc.bridging_artifacts_count}")
            lines.append(f"- **Transfer Success Rate:** {cc.knowledge_transfer_success_rate:.4f}")
            lines.append(f"- **Hash:** {cc.bridge_hash}")
            if cc.shared_concepts:
                lines.append(f"- **Shared Concepts:** {', '.join(cc.shared_concepts)}")
            lines.append("")

        if report.knowledge_decay:
            kd = report.knowledge_decay
            lines.append("## Knowledge Decay Projection")
            lines.append("")
            lines.append(f"- **Projection ID:** {kd.projection_id}")
            lines.append(f"- **Knowledge Asset:** {kd.knowledge_asset}")
            lines.append(f"- **Retention Rate:** {kd.current_retention_rate:.4f}")
            lines.append(f"- **Half-Life (years):** {kd.projected_half_life_years}")
            lines.append(f"- **Criticality:** {kd.criticality_score:.4f}")
            lines.append(f"- **Preservation Urgency:** {kd.preservation_urgency:.4f}")
            lines.append(f"- **Hash:** {kd.projection_hash}")
            if kd.decay_factors:
                lines.append(f"- **Decay Factors:** {', '.join(kd.decay_factors)}")
            if kd.refresh_mechanisms:
                lines.append(f"- **Refresh Mechanisms:** {', '.join(kd.refresh_mechanisms)}")
            lines.append("")

        return "\n".join(lines)

    def _render_html(self, report: PlanetaryKnowledgeReport) -> str:
        ts = report.generated_at.strftime("%Y-%m-%d %H:%M:%S UTC") if report.generated_at else "N/A"

        score_class = "score-high"
        if report.overall_planetary_knowledge_score < 0.5:
            score_class = "score-low"
        elif report.overall_planetary_knowledge_score < 0.8:
            score_class = "score-mid"

        parts: list[str] = []
        parts.append("<!DOCTYPE html>")
        parts.append('<html lang="en">')
        parts.append("<head>")
        parts.append('<meta charset="UTF-8">')
        parts.append('<meta name="viewport" content="width=device-width, initial-scale=1.0">')
        parts.append("<title>Planetary Knowledge Continuum Report</title>")
        parts.append("<style>")
        parts.append(
            "body{font-family:system-ui,sans-serif;max-width:900px;margin:0 auto;"
            "padding:2rem;background:#0f0f23;color:#e0e0e0}"
        )
        parts.append("h1{color:#7dd3fc;border-bottom:2px solid #334155;padding-bottom:.5rem}")
        parts.append("h2{color:#a5b4fc;margin-top:1.5rem}")
        parts.append(".card{background:#1e1e3f;border:1px solid #334155;border-radius:8px;padding:1rem;margin:1rem 0}")
        parts.append(".meta-header{display:flex;justify-content:space-between;flex-wrap:wrap;gap:1rem}")
        parts.append(".score{font-size:1.5rem;font-weight:700;padding:.5rem 1rem;border-radius:6px}")
        parts.append(".score-high{background:#065f46;color:#6ee7b7}")
        parts.append(".score-mid{background:#78350f;color:#fcd34d}")
        parts.append(".score-low{background:#7f1d1d;color:#fca5a5}")
        parts.append("table{border-collapse:collapse;width:100%;margin:.5rem 0}")
        parts.append("td,th{border:1px solid #334155;padding:.4rem .8rem;text-align:left}")
        parts.append("th{background:#1e1e3f;color:#a5b4fc}")
        parts.append(".field{color:#94a3b8;font-size:.85rem}")
        parts.append(".value{color:#e2e8f0}")
        parts.append("</style>")
        parts.append("</head>")
        parts.append("<body>")
        parts.append("<h1>Planetary Knowledge Continuum Report</h1>")
        parts.append('<div class="meta-header">')
        parts.append(f'<span>Report ID: <strong>{report.report_id}</strong></span>')
        parts.append(f'<span>Generated: <strong>{ts}</strong></span>')
        parts.append("</div>")
        parts.append(
            f'<div class="score {score_class}">Overall Planetary Knowledge Score: '
            f"{report.overall_planetary_knowledge_score:.4f}</div>"
        )
        parts.append(f"<p><em>{report.summary}</em></p>")

        if report.continuum_segment:
            cs = report.continuum_segment
            parts.append('<div class="card">')
            parts.append("<h2>Global Knowledge Continuum Segment</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{cs.segment_id}</span></p>")
            parts.append(f"<p><span class='field'>Domain:</span> <span class='value'>{cs.knowledge_domain}</span></p>")
            parts.append(f"<p><span class='field'>Period:</span> <span class='value'>{cs.time_period_start} to {cs.time_period_end}</span></p>")
            parts.append(f"<p><span class='field'>Coverage:</span> <span class='value'>{cs.segment_coverage:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Hash:</span> <span class='value' style='font-family:monospace;font-size:.85rem'>{cs.segment_hash}</span></p>")
            if cs.key_insights:
                parts.append(f"<p><span class='field'>Insights:</span> <span class='value'>{', '.join(cs.key_insights)}</span></p>")
            if cs.contributing_regions:
                parts.append(f"<p><span class='field'>Regions:</span> <span class='value'>{', '.join(cs.contributing_regions)}</span></p>")
            parts.append("</div>")

        if report.semantic_evolution:
            se = report.semantic_evolution
            parts.append('<div class="card">')
            parts.append("<h2>Federated Semantic Evolution</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{se.evolution_id}</span></p>")
            parts.append(f"<p><span class='field'>Domain:</span> <span class='value'>{se.semantic_domain}</span></p>")
            parts.append(f"<p><span class='field'>Round:</span> <span class='value'>{se.evolution_round}</span></p>")
            parts.append(f"<p><span class='field'>Drift Detected:</span> <span class='value'>{se.semantic_drift_detected}</span></p>")
            parts.append(f"<p><span class='field'>Drift Magnitude:</span> <span class='value'>{se.drift_magnitude:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Convergence Score:</span> <span class='value'>{se.convergence_score:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Ontology Version:</span> <span class='value'>{se.merged_ontology_version}</span></p>")
            parts.append(f"<p><span class='field'>Hash:</span> <span class='value' style='font-family:monospace;font-size:.85rem'>{se.evolution_hash}</span></p>")
            if se.participating_federations:
                parts.append(f"<p><span class='field'>Federations:</span> <span class='value'>{', '.join(se.participating_federations)}</span></p>")
            parts.append("</div>")

        if report.multilingual_fusion:
            mf = report.multilingual_fusion
            parts.append('<div class="card">')
            parts.append("<h2>Multilingual Industrial Knowledge Fusion</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{mf.fusion_id}</span></p>")
            parts.append(f"<p><span class='field'>Target Language:</span> <span class='value'>{mf.target_language}</span></p>")
            parts.append(f"<p><span class='field'>Translation Accuracy:</span> <span class='value'>{mf.translation_accuracy:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Semantic Preservation:</span> <span class='value'>{mf.semantic_preservation_score:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Entity Resolution:</span> <span class='value'>{mf.cross_lingual_entity_resolution:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Hash:</span> <span class='value' style='font-family:monospace;font-size:.85rem'>{mf.fusion_hash}</span></p>")
            if mf.source_languages:
                parts.append(f"<p><span class='field'>Source Languages:</span> <span class='value'>{', '.join(mf.source_languages)}</span></p>")
            if mf.knowledge_domains:
                parts.append(f"<p><span class='field'>Domains:</span> <span class='value'>{', '.join(mf.knowledge_domains)}</span></p>")
            if mf.fused_knowledge_artifacts:
                parts.append(f"<p><span class='field'>Artifacts:</span> <span class='value'>{', '.join(mf.fused_knowledge_artifacts)}</span></p>")
            parts.append("</div>")

        if report.knowledge_fidelity:
            kf = report.knowledge_fidelity
            parts.append('<div class="card">')
            parts.append("<h2>Long-Horizon Knowledge Fidelity</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{kf.fidelity_id}</span></p>")
            parts.append(f"<p><span class='field'>Origin Date:</span> <span class='value'>{kf.knowledge_origin_date}</span></p>")
            parts.append(f"<p><span class='field'>Fidelity Score:</span> <span class='value'>{kf.fidelity_score:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Information Loss Rate:</span> <span class='value'>{kf.information_loss_rate:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Preservation Method:</span> <span class='value'>{kf.preservation_method}</span></p>")
            parts.append(f"<p><span class='field'>Transmission Generations:</span> <span class='value'>{kf.transmission_generations}</span></p>")
            parts.append(f"<p><span class='field'>Corruption Detected:</span> <span class='value'>{kf.corruption_detected}</span></p>")
            parts.append(f"<p><span class='field'>Hash:</span> <span class='value' style='font-family:monospace;font-size:.85rem'>{kf.fidelity_hash}</span></p>")
            if kf.verification_sources:
                parts.append(f"<p><span class='field'>Verification Sources:</span> <span class='value'>{', '.join(kf.verification_sources)}</span></p>")
            parts.append("</div>")

        if report.global_causal:
            gc = report.global_causal
            parts.append('<div class="card">')
            parts.append("<h2>Global Causal Graph</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{gc.graph_id}</span></p>")
            parts.append(f"<p><span class='field'>Causal Edges:</span> <span class='value'>{gc.causal_edges_count}</span></p>")
            parts.append(f"<p><span class='field'>Strength Mean:</span> <span class='value'>{gc.causal_strength_mean:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Completeness:</span> <span class='value'>{gc.graph_completeness:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Verified Edges:</span> <span class='value'>{gc.verified_edges_pct:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Hash:</span> <span class='value' style='font-family:monospace;font-size:.85rem'>{gc.graph_hash}</span></p>")
            if gc.root_cause_nodes:
                parts.append(f"<p><span class='field'>Root Causes:</span> <span class='value'>{', '.join(gc.root_cause_nodes)}</span></p>")
            if gc.effect_nodes:
                parts.append(f"<p><span class='field'>Effects:</span> <span class='value'>{', '.join(gc.effect_nodes)}</span></p>")
            if gc.confounding_factors:
                parts.append(f"<p><span class='field'>Confounders:</span> <span class='value'>{', '.join(gc.confounding_factors)}</span></p>")
            parts.append("</div>")

        if report.cross_cultural:
            cc = report.cross_cultural
            parts.append('<div class="card">')
            parts.append("<h2>Cross-Cultural Knowledge Bridge</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{cc.bridge_id}</span></p>")
            parts.append(f"<p><span class='field'>Culture A:</span> <span class='value'>{cc.culture_a}</span></p>")
            parts.append(f"<p><span class='field'>Culture B:</span> <span class='value'>{cc.culture_b}</span></p>")
            parts.append(f"<p><span class='field'>Translation Equivalence:</span> <span class='value'>{cc.translation_equivalence_score:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Context Preservation:</span> <span class='value'>{cc.cultural_context_preservation:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Bridging Artifacts:</span> <span class='value'>{cc.bridging_artifacts_count}</span></p>")
            parts.append(f"<p><span class='field'>Transfer Success Rate:</span> <span class='value'>{cc.knowledge_transfer_success_rate:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Hash:</span> <span class='value' style='font-family:monospace;font-size:.85rem'>{cc.bridge_hash}</span></p>")
            if cc.shared_concepts:
                parts.append(f"<p><span class='field'>Shared Concepts:</span> <span class='value'>{', '.join(cc.shared_concepts)}</span></p>")
            parts.append("</div>")

        if report.knowledge_decay:
            kd = report.knowledge_decay
            parts.append('<div class="card">')
            parts.append("<h2>Knowledge Decay Projection</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{kd.projection_id}</span></p>")
            parts.append(f"<p><span class='field'>Knowledge Asset:</span> <span class='value'>{kd.knowledge_asset}</span></p>")
            parts.append(f"<p><span class='field'>Retention Rate:</span> <span class='value'>{kd.current_retention_rate:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Half-Life (years):</span> <span class='value'>{kd.projected_half_life_years}</span></p>")
            parts.append(f"<p><span class='field'>Criticality:</span> <span class='value'>{kd.criticality_score:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Preservation Urgency:</span> <span class='value'>{kd.preservation_urgency:.4f}</span></p>")
            parts.append(f"<p><span class='field'>Hash:</span> <span class='value' style='font-family:monospace;font-size:.85rem'>{kd.projection_hash}</span></p>")
            if kd.decay_factors:
                parts.append(f"<p><span class='field'>Decay Factors:</span> <span class='value'>{', '.join(kd.decay_factors)}</span></p>")
            if kd.refresh_mechanisms:
                parts.append(f"<p><span class='field'>Refresh Mechanisms:</span> <span class='value'>{', '.join(kd.refresh_mechanisms)}</span></p>")
            parts.append("</div>")

        parts.append("</body>")
        parts.append("</html>")
        return "\n".join(parts)

    def _render_grafana(self, report: PlanetaryKnowledgeReport) -> dict[str, Any]:
        panels: list[dict[str, Any]] = [
            {
                "title": "Overall Planetary Knowledge Score",
                "type": "gauge",
                "value": round(report.overall_planetary_knowledge_score, 4),
                "max": 100,
            }
        ]

        if report.continuum_segment:
            panels.append({
                "title": "Continuum Segment Coverage",
                "type": "gauge",
                "value": round(report.continuum_segment.segment_coverage * 100, 4),
                "max": 100,
            })

        if report.semantic_evolution:
            panels.append({
                "title": "Semantic Convergence Score",
                "type": "gauge",
                "value": round(report.semantic_evolution.convergence_score * 100, 4),
                "max": 100,
            })

        if report.multilingual_fusion:
            panels.append({
                "title": "Semantic Preservation Score",
                "type": "gauge",
                "value": round(report.multilingual_fusion.semantic_preservation_score * 100, 4),
                "max": 100,
            })

        if report.knowledge_fidelity:
            panels.append({
                "title": "Knowledge Fidelity Score",
                "type": "gauge",
                "value": round(report.knowledge_fidelity.fidelity_score * 100, 4),
                "max": 100,
            })

        if report.global_causal:
            panels.append({
                "title": "Causal Graph Completeness",
                "type": "gauge",
                "value": round(report.global_causal.graph_completeness * 100, 4),
                "max": 100,
            })

        if report.cross_cultural:
            panels.append({
                "title": "Translation Equivalence Score",
                "type": "gauge",
                "value": round(report.cross_cultural.translation_equivalence_score * 100, 4),
                "max": 100,
            })

        if report.knowledge_decay:
            panels.append({
                "title": "Knowledge Retention Rate",
                "type": "gauge",
                "value": round(report.knowledge_decay.current_retention_rate * 100, 4),
                "max": 100,
            })

        return {
            "dashboard": {
                "title": "Planetary Knowledge Continuum Dashboard",
                "panels": panels,
            }
        }
