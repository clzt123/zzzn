from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any

from metacivilization.governance.schemas import MetaCivilizationGovernanceReport


class MetaCivilizationGovernanceReporter:
    """Exports MetaCivilizationGovernanceReport in JSON, Markdown, and HTML formats.

    Creates the output directory if it does not exist, then writes three
    report representations for different consumption contexts:
      - JSON: machine-readable, full structured data
      - Markdown: human-readable report with tables
      - HTML: styled standalone report page
    """

    def __init__(self, output_dir: str | None = None) -> None:
        self._output_dir = output_dir or "."

    def export_json(self, report: MetaCivilizationGovernanceReport, filename: str | None = None) -> str:
        path = self._ensure_dir(filename or "meta_civilization_governance_report.json")
        data = self._report_to_dict(report)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str, ensure_ascii=False)
        return path

    def export_markdown(self, report: MetaCivilizationGovernanceReport, filename: str | None = None) -> str:
        path = self._ensure_dir(filename or "meta_civilization_governance_report.md")
        md = self._render_markdown(report)
        with open(path, "w", encoding="utf-8") as f:
            f.write(md)
        return path

    def export_html(self, report: MetaCivilizationGovernanceReport, filename: str | None = None) -> str:
        path = self._ensure_dir(filename or "meta_civilization_governance_report.html")
        html = self._render_html(report)
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        return path

    def _ensure_dir(self, filename: str) -> str:
        os.makedirs(self._output_dir, exist_ok=True)
        return os.path.join(self._output_dir, filename)

    def _report_to_dict(self, report: MetaCivilizationGovernanceReport) -> dict[str, Any]:
        result: dict[str, Any] = {
            "report_id": report.report_id,
            "generated_at": report.generated_at.isoformat() if report.generated_at else None,
            "overall_meta_score": report.overall_meta_score,
            "summary": report.summary,
        }
        if report.meta_governance_lattice:
            lat = report.meta_governance_lattice
            result["meta_governance_lattice"] = {
                "lattice_id": lat.lattice_id,
                "governance_dimensions": lat.governance_dimensions,
                "lattice_nodes": lat.lattice_nodes,
                "cross_linkage_density": lat.cross_linkage_density,
                "lattice_stability": lat.lattice_stability,
            }
        if report.transcendent_treaty_orchestration:
            tre = report.transcendent_treaty_orchestration
            result["transcendent_treaty_orchestration"] = {
                "orchestration_id": tre.orchestration_id,
                "participating_civilizations": tre.participating_civilizations,
                "transcendent_clauses": tre.transcendent_clauses,
                "orchestration_depth": tre.orchestration_depth,
                "treaty_transcendence_score": tre.treaty_transcendence_score,
            }
        if report.sovereign_civilization_harmonization:
            har = report.sovereign_civilization_harmonization
            result["sovereign_civilization_harmonization"] = {
                "harmonization_id": har.harmonization_id,
                "source_civilizations": har.source_civilizations,
                "harmonized_policies": har.harmonized_policies,
                "conflict_resolution_count": har.conflict_resolution_count,
                "harmonization_coherence": har.harmonization_coherence,
            }
        if report.continuity_preserving_governance_inheritance:
            inh = report.continuity_preserving_governance_inheritance
            result["continuity_preserving_governance_inheritance"] = {
                "inheritance_id": inh.inheritance_id,
                "parent_governance": inh.parent_governance,
                "inherited_rules": inh.inherited_rules,
                "inheritance_generation": inh.inheritance_generation,
                "continuity_preservation_pct": inh.continuity_preservation_pct,
            }
        if report.autonomous_governance_transcendence:
            trn = report.autonomous_governance_transcendence
            result["autonomous_governance_transcendence"] = {
                "transcendence_id": trn.transcendence_id,
                "transcendence_dimensions": trn.transcendence_dimensions,
                "self_evolution_cycles": trn.self_evolution_cycles,
                "transcendence_progress": trn.transcendence_progress,
                "transcendence_stability": trn.transcendence_stability,
            }
        if report.immutable_meta_governance_ledger:
            led = report.immutable_meta_governance_ledger
            result["immutable_meta_governance_ledger"] = {
                "ledger_id": led.ledger_id,
                "entry_type": led.entry_type,
                "meta_content_hash": led.meta_content_hash,
                "previous_meta_hash": led.previous_meta_hash,
                "immutable_proof": led.immutable_proof,
            }
        if report.civilization_coherence_score:
            coh = report.civilization_coherence_score
            result["civilization_coherence_score"] = {
                "coherence_id": coh.coherence_id,
                "normative_coherence": coh.normative_coherence,
                "institutional_coherence": coh.institutional_coherence,
                "cultural_coherence": coh.cultural_coherence,
                "overall_coherence": coh.overall_coherence,
            }
        return result

    def _render_markdown(self, report: MetaCivilizationGovernanceReport) -> str:
        lines: list[str] = []
        lines.append("# Meta-Civilization Governance Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}  ")
        ts = report.generated_at.strftime("%Y-%m-%d %H:%M:%S UTC") if report.generated_at else "N/A"
        lines.append(f"**Generated At:** {ts}  ")
        lines.append(f"**Overall Meta-Score:** {report.overall_meta_score:.4f}  ")
        lines.append("")
        lines.append(report.summary)
        lines.append("")

        if report.meta_governance_lattice:
            lat = report.meta_governance_lattice
            lines.append("## Meta-Governance Lattice")
            lines.append("")
            lines.append(f"- **Lattice ID:** {lat.lattice_id}")
            lines.append(f"- **Nodes:** {lat.lattice_nodes}")
            lines.append(f"- **Cross-Linkage Density:** {lat.cross_linkage_density:.4f}")
            lines.append(f"- **Lattice Stability:** {lat.lattice_stability:.4f}")
            if lat.governance_dimensions:
                lines.append(f"- **Dimensions:** {', '.join(lat.governance_dimensions)}")
            lines.append("")

        if report.transcendent_treaty_orchestration:
            tre = report.transcendent_treaty_orchestration
            lines.append("## Transcendent Treaty Orchestration")
            lines.append("")
            lines.append(f"- **Orchestration ID:** {tre.orchestration_id}")
            lines.append(f"- **Depth:** {tre.orchestration_depth}")
            lines.append(f"- **Transcendence Score:** {tre.treaty_transcendence_score:.4f}")
            if tre.participating_civilizations:
                lines.append(f"- **Civilizations:** {', '.join(tre.participating_civilizations)}")
            if tre.transcendent_clauses:
                lines.append(f"- **Clauses:** {', '.join(tre.transcendent_clauses)}")
            lines.append("")

        if report.sovereign_civilization_harmonization:
            har = report.sovereign_civilization_harmonization
            lines.append("## Sovereign Civilization Harmonization")
            lines.append("")
            lines.append(f"- **Harmonization ID:** {har.harmonization_id}")
            lines.append(f"- **Harmonized Policies:** {har.harmonized_policies}")
            lines.append(f"- **Conflict Resolutions:** {har.conflict_resolution_count}")
            lines.append(f"- **Harmonization Coherence:** {har.harmonization_coherence:.4f}")
            if har.source_civilizations:
                lines.append(f"- **Sources:** {', '.join(har.source_civilizations)}")
            lines.append("")

        if report.continuity_preserving_governance_inheritance:
            inh = report.continuity_preserving_governance_inheritance
            lines.append("## Continuity-Preserving Governance Inheritance")
            lines.append("")
            lines.append(f"- **Inheritance ID:** {inh.inheritance_id}")
            lines.append(f"- **Parent:** {inh.parent_governance}")
            lines.append(f"- **Generation:** {inh.inheritance_generation}")
            lines.append(f"- **Continuity Preservation:** {inh.continuity_preservation_pct:.2f}%")
            if inh.inherited_rules:
                lines.append(f"- **Rules:** {', '.join(inh.inherited_rules)}")
            lines.append("")

        if report.autonomous_governance_transcendence:
            trn = report.autonomous_governance_transcendence
            lines.append("## Autonomous Governance Transcendence")
            lines.append("")
            lines.append(f"- **Transcendence ID:** {trn.transcendence_id}")
            lines.append(f"- **Self-Evolution Cycles:** {trn.self_evolution_cycles}")
            lines.append(f"- **Progress:** {trn.transcendence_progress:.4f}")
            lines.append(f"- **Stability:** {trn.transcendence_stability:.4f}")
            if trn.transcendence_dimensions:
                lines.append(f"- **Dimensions:** {', '.join(trn.transcendence_dimensions)}")
            lines.append("")

        if report.immutable_meta_governance_ledger:
            led = report.immutable_meta_governance_ledger
            lines.append("## Immutable Meta-Governance Ledger")
            lines.append("")
            lines.append(f"- **Ledger ID:** {led.ledger_id}")
            lines.append(f"- **Entry Type:** {led.entry_type}")
            lines.append(f"- **Content Hash:** {led.meta_content_hash}")
            lines.append(f"- **Previous Hash:** {led.previous_meta_hash}")
            lines.append(f"- **Proof:** {led.immutable_proof}")
            lines.append("")

        if report.civilization_coherence_score:
            coh = report.civilization_coherence_score
            lines.append("## Civilization Coherence Score")
            lines.append("")
            lines.append(f"- **Coherence ID:** {coh.coherence_id}")
            lines.append("| Dimension | Score |")
            lines.append("|-----------|-------|")
            lines.append(f"| Normative | {coh.normative_coherence:.4f} |")
            lines.append(f"| Institutional | {coh.institutional_coherence:.4f} |")
            lines.append(f"| Cultural | {coh.cultural_coherence:.4f} |")
            lines.append(f"| **Overall** | **{coh.overall_coherence:.4f}** |")
            lines.append("")

        return "\n".join(lines)

    def _render_html(self, report: MetaCivilizationGovernanceReport) -> str:
        ts = report.generated_at.strftime("%Y-%m-%d %H:%M:%S UTC") if report.generated_at else "N/A"

        score_class = "score-high"
        if report.overall_meta_score < 0.5:
            score_class = "score-low"
        elif report.overall_meta_score < 0.8:
            score_class = "score-mid"

        parts: list[str] = []
        parts.append("<!DOCTYPE html>")
        parts.append('<html lang="en">')
        parts.append("<head>")
        parts.append('<meta charset="UTF-8">')
        parts.append('<meta name="viewport" content="width=device-width, initial-scale=1.0">')
        parts.append("<title>Meta-Civilization Governance Report</title>")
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
        parts.append(f".score-high{{background:#065f46;color:#6ee7b7}}")
        parts.append(f".score-mid{{background:#78350f;color:#fcd34d}}")
        parts.append(f".score-low{{background:#7f1d1d;color:#fca5a5}}")
        parts.append("table{border-collapse:collapse;width:100%;margin:.5rem 0}")
        parts.append("td,th{border:1px solid #334155;padding:.4rem .8rem;text-align:left}")
        parts.append("th{background:#1e1e3f;color:#a5b4fc}")
        parts.append(".field{color:#94a3b8;font-size:.85rem}")
        parts.append(".value{color:#e2e8f0}")
        parts.append("</style>")
        parts.append("</head>")
        parts.append("<body>")
        parts.append("<h1>Meta-Civilization Governance Report</h1>")
        parts.append('<div class="meta-header">')
        parts.append(f'<span>Report ID: <strong>{report.report_id}</strong></span>')
        parts.append(f'<span>Generated: <strong>{ts}</strong></span>')
        parts.append("</div>")
        parts.append(
            f'<div class="score {score_class}">Overall Meta-Score: '
            f"{report.overall_meta_score:.4f}</div>"
        )
        parts.append(f"<p><em>{report.summary}</em></p>")

        if report.meta_governance_lattice:
            lat = report.meta_governance_lattice
            parts.append('<div class="card">')
            parts.append("<h2>Meta-Governance Lattice</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{lat.lattice_id}</span></p>")
            parts.append(f"<p><span class='field'>Nodes:</span> <span class='value'>{lat.lattice_nodes}</span></p>")
            parts.append(
                f"<p><span class='field'>Cross-Linkage Density:</span> "
                f"<span class='value'>{lat.cross_linkage_density:.4f}</span></p>"
            )
            parts.append(
                f"<p><span class='field'>Lattice Stability:</span> "
                f"<span class='value'>{lat.lattice_stability:.4f}</span></p>"
            )
            if lat.governance_dimensions:
                parts.append(
                    f"<p><span class='field'>Dimensions:</span> "
                    f"<span class='value'>{', '.join(lat.governance_dimensions)}</span></p>"
                )
            parts.append("</div>")

        if report.transcendent_treaty_orchestration:
            tre = report.transcendent_treaty_orchestration
            parts.append('<div class="card">')
            parts.append("<h2>Transcendent Treaty Orchestration</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{tre.orchestration_id}</span></p>")
            parts.append(f"<p><span class='field'>Depth:</span> <span class='value'>{tre.orchestration_depth}</span></p>")
            parts.append(
                f"<p><span class='field'>Transcendence Score:</span> "
                f"<span class='value'>{tre.treaty_transcendence_score:.4f}</span></p>"
            )
            if tre.participating_civilizations:
                parts.append(
                    f"<p><span class='field'>Civilizations:</span> "
                    f"<span class='value'>{', '.join(tre.participating_civilizations)}</span></p>"
                )
            if tre.transcendent_clauses:
                parts.append(
                    f"<p><span class='field'>Clauses:</span> "
                    f"<span class='value'>{', '.join(tre.transcendent_clauses)}</span></p>"
                )
            parts.append("</div>")

        if report.sovereign_civilization_harmonization:
            har = report.sovereign_civilization_harmonization
            parts.append('<div class="card">')
            parts.append("<h2>Sovereign Civilization Harmonization</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{har.harmonization_id}</span></p>")
            parts.append(
                f"<p><span class='field'>Harmonized Policies:</span> "
                f"<span class='value'>{har.harmonized_policies}</span></p>"
            )
            parts.append(
                f"<p><span class='field'>Conflict Resolutions:</span> "
                f"<span class='value'>{har.conflict_resolution_count}</span></p>"
            )
            parts.append(
                f"<p><span class='field'>Harmonization Coherence:</span> "
                f"<span class='value'>{har.harmonization_coherence:.4f}</span></p>"
            )
            if har.source_civilizations:
                parts.append(
                    f"<p><span class='field'>Sources:</span> "
                    f"<span class='value'>{', '.join(har.source_civilizations)}</span></p>"
                )
            parts.append("</div>")

        if report.continuity_preserving_governance_inheritance:
            inh = report.continuity_preserving_governance_inheritance
            parts.append('<div class="card">')
            parts.append("<h2>Continuity-Preserving Governance Inheritance</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{inh.inheritance_id}</span></p>")
            parts.append(f"<p><span class='field'>Parent:</span> <span class='value'>{inh.parent_governance}</span></p>")
            parts.append(
                f"<p><span class='field'>Generation:</span> "
                f"<span class='value'>{inh.inheritance_generation}</span></p>"
            )
            parts.append(
                f"<p><span class='field'>Continuity Preservation:</span> "
                f"<span class='value'>{inh.continuity_preservation_pct:.2f}%</span></p>"
            )
            if inh.inherited_rules:
                parts.append(
                    f"<p><span class='field'>Rules:</span> "
                    f"<span class='value'>{', '.join(inh.inherited_rules)}</span></p>"
                )
            parts.append("</div>")

        if report.autonomous_governance_transcendence:
            trn = report.autonomous_governance_transcendence
            parts.append('<div class="card">')
            parts.append("<h2>Autonomous Governance Transcendence</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{trn.transcendence_id}</span></p>")
            parts.append(
                f"<p><span class='field'>Self-Evolution Cycles:</span> "
                f"<span class='value'>{trn.self_evolution_cycles}</span></p>"
            )
            parts.append(
                f"<p><span class='field'>Progress:</span> "
                f"<span class='value'>{trn.transcendence_progress:.4f}</span></p>"
            )
            parts.append(
                f"<p><span class='field'>Stability:</span> "
                f"<span class='value'>{trn.transcendence_stability:.4f}</span></p>"
            )
            if trn.transcendence_dimensions:
                parts.append(
                    f"<p><span class='field'>Dimensions:</span> "
                    f"<span class='value'>{', '.join(trn.transcendence_dimensions)}</span></p>"
                )
            parts.append("</div>")

        if report.immutable_meta_governance_ledger:
            led = report.immutable_meta_governance_ledger
            parts.append('<div class="card">')
            parts.append("<h2>Immutable Meta-Governance Ledger</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{led.ledger_id}</span></p>")
            parts.append(f"<p><span class='field'>Entry Type:</span> <span class='value'>{led.entry_type}</span></p>")
            parts.append(
                f"<p><span class='field'>Content Hash:</span> "
                f"<span class='value' style='font-family:monospace;font-size:.85rem'>{led.meta_content_hash}</span></p>"
            )
            parts.append(
                f"<p><span class='field'>Previous Hash:</span> "
                f"<span class='value' style='font-family:monospace;font-size:.85rem'>{led.previous_meta_hash}</span></p>"
            )
            parts.append(
                f"<p><span class='field'>Proof:</span> "
                f"<span class='value' style='font-family:monospace;font-size:.85rem'>{led.immutable_proof}</span></p>"
            )
            parts.append("</div>")

        if report.civilization_coherence_score:
            coh = report.civilization_coherence_score
            parts.append('<div class="card">')
            parts.append("<h2>Civilization Coherence Score</h2>")
            parts.append(f"<p><span class='field'>ID:</span> <span class='value'>{coh.coherence_id}</span></p>")
            parts.append("<table>")
            parts.append("<tr><th>Dimension</th><th>Score</th></tr>")
            parts.append(f"<tr><td>Normative</td><td>{coh.normative_coherence:.4f}</td></tr>")
            parts.append(f"<tr><td>Institutional</td><td>{coh.institutional_coherence:.4f}</td></tr>")
            parts.append(f"<tr><td>Cultural</td><td>{coh.cultural_coherence:.4f}</td></tr>")
            parts.append(
                f"<tr><td><strong>Overall</strong></td><td><strong>{coh.overall_coherence:.4f}</strong></td></tr>"
            )
            parts.append("</table>")
            parts.append("</div>")

        parts.append("</body>")
        parts.append("</html>")
        return "\n".join(parts)
