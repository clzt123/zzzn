"""ConstitutionalEvolutionReporter — exports evolution reports in multiple formats."""
from __future__ import annotations

import json
from typing import Any

from constitutional.evolution.schemas import ConstitutionalEvolutionReport


class ConstitutionalEvolutionReporter:
    """Exports ConstitutionalEvolutionReport objects in JSON, Markdown, and HTML."""

    def export_json(self, report: ConstitutionalEvolutionReport, indent: int = 2) -> str:
        """Export the report as a JSON string.

        Parameters
        ----------
        report : ConstitutionalEvolutionReport
        indent : int

        Returns
        -------
        str
        """
        return json.dumps(_model_to_dict(report), indent=indent, default=str)

    def export_markdown(self, report: ConstitutionalEvolutionReport) -> str:
        """Export the report as a Markdown string.

        Parameters
        ----------
        report : ConstitutionalEvolutionReport

        Returns
        -------
        str
        """
        lines: list[str] = []
        lines.append(f"# Constitutional Evolution Report")
        lines.append(f"")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated At:** {report.generated_at}")
        lines.append(f"**Overall Evolution Score:** {report.overall_evolution_score}")
        lines.append(f"")
        lines.append(f"## Summary")
        lines.append(f"")
        lines.append(report.summary)
        lines.append(f"")

        # Evolution
        if report.evolution:
            evo = report.evolution
            lines.append(f"## Evolution")
            lines.append(f"")
            lines.append(f"- **Generation:** {evo.evolution_generation}")
            lines.append(f"- **Fitness:** {evo.evolution_fitness}")
            lines.append(f"- **Survival Score:** {evo.survival_score}")
            lines.append(f"- **Mutation Events:** {len(evo.mutation_events)}")
            lines.append(f"")

        # Mutations
        if report.mutations:
            lines.append(f"## Mutations")
            lines.append(f"")
            for m in report.mutations:
                lines.append(
                    f"- `{m.mutation_type}` on `{m.mutation_target[:60]}`: "
                    f"impact={m.mutation_impact_score}, "
                    f"rollback={m.rollback_hash[:16]}"
                )
            lines.append(f"")

        # Amendments
        if report.amendments:
            lines.append(f"## Amendments")
            lines.append(f"")
            for a in report.amendments:
                lines.append(
                    f"- **Signed:** {a.amendment_signature[:16]} "
                    f"(continuity={a.continuity_preserved}, "
                    f"gen={a.generation_inherited})"
                )
            lines.append(f"")

        # Survival Score
        if report.survival_score:
            s = report.survival_score
            lines.append(f"## Survival Score")
            lines.append(f"")
            lines.append(f"- Adaptive Capacity: {s.adaptive_capacity}")
            lines.append(f"- Environmental Fit: {s.environmental_fit}")
            lines.append(f"- Mutation Resilience: {s.mutation_resilience}")
            lines.append(f"- Overall: {s.overall_survival_score}")
            lines.append(f"")

        # Mutation Control
        if report.mutation_control:
            c = report.mutation_control
            lines.append(f"## Mutation Control")
            lines.append(f"")
            lines.append(f"- Rate: {c.mutation_rate}")
            lines.append(f"- Stability: {c.mutation_stability}")
            lines.append(f"- Effectiveness: {c.control_effectiveness}")
            lines.append(f"")

        # Inheritance Graph
        if report.inheritance_graph:
            ig = report.inheritance_graph
            lines.append(f"## Inheritance Graph")
            lines.append(f"")
            lines.append(f"- Parent: `{ig.parent_constitution[:32]}`")
            lines.append(f"- Depth: {ig.inheritance_depth}")
            lines.append(f"- Integrity: {ig.inheritance_integrity}")
            lines.append(f"- Children: {len(ig.child_constitutions)}")
            lines.append(f"")

        # Replays
        if report.replays:
            lines.append(f"## Replays")
            lines.append(f"")
            for r in report.replays:
                lines.append(
                    f"- Fidelity: {r.replay_fidelity}, "
                    f"Steps: {len(r.replay_sequence)}"
                )
            lines.append(f"")

        return "\n".join(lines)

    def export_html(self, report: ConstitutionalEvolutionReport) -> str:
        """Export the report as an HTML string.

        Parameters
        ----------
        report : ConstitutionalEvolutionReport

        Returns
        -------
        str
        """
        md = self.export_markdown(report)
        html: str = (
            "<html><head><meta charset='utf-8'>"
            "<title>Constitutional Evolution Report</title>"
            "<style>"
            "body{font-family:sans-serif;max-width:800px;margin:0 auto;padding:2em;"
            "background:#0a0a1a;color:#e0e0e0;}"
            "h1{color:#00ff88;}h2{color:#00ccff;border-bottom:1px solid #333;"
            "padding-bottom:4px;}"
            "pre{background:#111122;padding:1em;border-radius:4px;overflow-x:auto;}"
            "code{background:#111122;padding:2px 6px;border-radius:3px;}"
            "</style>"
            "</head><body><pre>" + md.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;") + "</pre></body></html>"
        )
        return html


def _model_to_dict(obj: Any) -> Any:
    """Recursively convert a Pydantic model (or list/dict) into plain Python objects."""
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json")
    if isinstance(obj, dict):
        return {k: _model_to_dict(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_model_to_dict(item) for item in obj]
    return obj
