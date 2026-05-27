"""simulation/civilization/reporter — JSON, MD, HTML, Grafana JSON export for civilization simulation reports"""

from __future__ import annotations

import json
from pathlib import Path

from simulation.civilization.schemas import CivilizationSimulationReport


class CivilizationSimulationReporter:
    """Exports civilization simulation reports in JSON, Markdown, HTML, and Grafana JSON formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: CivilizationSimulationReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: CivilizationSimulationReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Civilization Simulation Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Simulation Score:** {report.overall_simulation_score:.1f}%")
        lines.append("")

        if report.replays:
            lines.append("## Civilization Replays")
            for r in report.replays:
                lines.append(f"- **{r.scenario_name}**: fidelity={r.replay_fidelity_pct:.1f}%, seed={r.replay_seed}")
            lines.append("")

        if report.governance_simulations:
            lines.append("## Governance Future Simulations")
            for g in report.governance_simulations:
                lines.append(f"- **{g.governance_model}**: period={g.simulated_period_days}d, confidence={g.simulation_confidence:.1f}%, branches={g.branching_scenarios}")
            lines.append("")

        if report.ecosystem_simulations:
            lines.append("## Ecosystem Evolution Simulations")
            for e in report.ecosystem_simulations:
                lines.append(f"- Steps: {e.evolution_steps}, equilibrium={e.final_equilibrium_score:.3f}, behaviors={len(e.emergent_behaviors)}")
            lines.append("")

        if report.mutation_replays:
            lines.append("## Constitutional Mutation Replays")
            for m in report.mutation_replays:
                lines.append(f"- Consistency: {m.replay_consistency:.1f}%, impact={m.mutation_impact_score:.3f}")
            lines.append("")

        if report.stress_tests:
            lines.append("## Sovereignty Stress Tests")
            for s in report.stress_tests:
                lines.append(f"- Resilience: {s.resilience_under_stress:.1f}%, recovery={s.recovery_capability:.3f}, scenarios={len(s.stress_scenarios)}")
            lines.append("")

        if report.resilience_scores:
            lines.append("## Civilization Resilience Scores")
            for rs in report.resilience_scores:
                dims_str = ", ".join(f"{k}={v:.2f}" for k, v in rs.resilience_dimensions.items())
                lines.append(f"- Overall: {rs.overall_resilience:.3f}, stress_tol={rs.stress_tolerance:.3f}, adapt={rs.adaptation_speed:.3f}")
                lines.append(f"  Dimensions: {dims_str}")
            lines.append("")

        if report.timeline_replays:
            lines.append("## Timeline Replays")
            for t in report.timeline_replays:
                lines.append(f"- {t.start_epoch} to {t.end_epoch}: events={len(t.timeline_events)}, divergence={t.divergence_index:.3f}, branches={t.branching_points}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: CivilizationSimulationReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"

        total_items = (
            len(report.replays)
            + len(report.governance_simulations)
            + len(report.ecosystem_simulations)
            + len(report.mutation_replays)
            + len(report.stress_tests)
            + len(report.resilience_scores)
            + len(report.timeline_replays)
        )

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Civilization Simulation Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .score {{ font-size: 48px; font-weight: bold; color: #1a5276; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
        .panel h2 {{ border-bottom: 2px solid #1a5276; padding-bottom: 5px; }}
        ul {{ list-style: none; padding-left: 0; }}
        li {{ padding: 3px 0; }}
    </style>
</head>
<body>
    <h1>Civilization Simulation Report</h1>
    <div class="score">Score: {report.overall_simulation_score:.1f}%</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    <div class="panel">
        <h2>Component Summary</h2>
        <ul>
            <li>Civilization Replays: {len(report.replays)}</li>
            <li>Governance Simulations: {len(report.governance_simulations)}</li>
            <li>Ecosystem Simulations: {len(report.ecosystem_simulations)}</li>
            <li>Mutation Replays: {len(report.mutation_replays)}</li>
            <li>Stress Tests: {len(report.stress_tests)}</li>
            <li>Resilience Scores: {len(report.resilience_scores)}</li>
            <li>Timeline Replays: {len(report.timeline_replays)}</li>
            <li><strong>Total Items: {total_items}</strong></li>
        </ul>
    </div>
    <div class="panel"><h2>Summary</h2><p>{report.summary}</p></div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana_json(self, report: CivilizationSimulationReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"

        grafana_payload = {
            "dashboard": {
                "title": f"Civilization Simulation — {report.report_id}",
                "panels": [
                    {
                        "title": "Overall Score",
                        "type": "gauge",
                        "targets": [{"value": report.overall_simulation_score}],
                    },
                    {
                        "title": "Civilization Replays",
                        "type": "stat",
                        "targets": [{"count": len(report.replays)}],
                    },
                    {
                        "title": "Governance Simulations",
                        "type": "stat",
                        "targets": [{"count": len(report.governance_simulations)}],
                    },
                    {
                        "title": "Ecosystem Simulations",
                        "type": "stat",
                        "targets": [{"count": len(report.ecosystem_simulations)}],
                    },
                    {
                        "title": "Mutation Replays",
                        "type": "stat",
                        "targets": [{"count": len(report.mutation_replays)}],
                    },
                    {
                        "title": "Stress Tests",
                        "type": "stat",
                        "targets": [{"count": len(report.stress_tests)}],
                    },
                    {
                        "title": "Resilience Scores",
                        "type": "stat",
                        "targets": [{"count": len(report.resilience_scores)}],
                    },
                    {
                        "title": "Timeline Replays",
                        "type": "stat",
                        "targets": [{"count": len(report.timeline_replays)}],
                    },
                ],
                "timestamp": report.generated_at.isoformat(),
                "summary": report.summary,
            }
        }

        path.write_text(json.dumps(grafana_payload, indent=2), encoding="utf-8")
        return str(path)
