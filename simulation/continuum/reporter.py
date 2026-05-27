"""simulation/continuum/reporter — JSON, MD, HTML export for continuum simulation reports"""

from __future__ import annotations

import json
from pathlib import Path

from simulation.continuum.schemas import ContinuumSimulationReport


class ContinuumSimulationReporter:
    """Exports continuum simulation reports in JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: ContinuumSimulationReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: ContinuumSimulationReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Continuum Simulation Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Simulation Score:** {report.overall_simulation_score:.1f}%")
        lines.append("")

        if report.continuity_replays:
            lines.append("## Continuity Replays")
            for r in report.continuity_replays:
                lines.append(
                    f"- **{r.replay_id}**: integrity={r.replay_integrity:.1f}%, "
                    f"verified={'Yes' if r.replay_verified else 'No'}"
                )
            lines.append("")

        if report.constitutional_replays:
            lines.append("## Constitutional Future Replays")
            for c in report.constitutional_replays:
                lines.append(
                    f"- **{c.future_scenario}**: "
                    f"fidelity={c.future_replay_fidelity:.1f}%, "
                    f"branching={c.branching_factor}"
                )
            lines.append("")

        if report.ecosystem_simulations:
            lines.append("## Ecosystem Survivability Simulations")
            for e in report.ecosystem_simulations:
                lines.append(
                    f"- Steps: {e.simulation_steps}, "
                    f"survival_prob={e.survival_probability:.4f}"
                )
            lines.append("")

        if report.immortality_simulations:
            lines.append("## Governance Immortality Simulations")
            for g in report.immortality_simulations:
                lines.append(
                    f"- **{g.governance_model}**: "
                    f"score={g.immortality_score:.2f}, "
                    f"decay_rate={g.institutional_decay_rate:.4f}"
                )
            lines.append("")

        if report.horizon_replays:
            lines.append("## Long Horizon Deterministic Replays")
            for h in report.horizon_replays:
                lines.append(
                    f"- Horizon: {h.horizon_years:.0f} years, "
                    f"fidelity={h.horizon_fidelity:.1f}%, "
                    f"determinism={'Verified' if h.determinism_verified else 'Not Verified'}"
                )
            lines.append("")

        if report.stress_tests:
            lines.append("## Existential Stress Tests")
            for s in report.stress_tests:
                lines.append(
                    f"- Scenarios: {len(s.stress_scenarios)}, "
                    f"resilience={s.stress_resilience:.1f}%, "
                    f"breaking_point={'Yes' if s.breaking_point_detected else 'No'}"
                )
            lines.append("")

        if report.resilience_score:
            rs = report.resilience_score
            lines.append("## Continuity Resilience Score")
            lines.append(f"- Continuity Strength: {rs.continuity_strength:.4f}")
            lines.append(f"- Adaptation Speed: {rs.adaptation_speed:.4f}")
            lines.append(f"- Recovery Capacity: {rs.recovery_capacity:.4f}")
            lines.append(f"- **Overall Continuity Resilience: {rs.overall_continuity_resilience:.4f}**")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: ContinuumSimulationReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"

        total_items = (
            len(report.continuity_replays)
            + len(report.constitutional_replays)
            + len(report.ecosystem_simulations)
            + len(report.immortality_simulations)
            + len(report.horizon_replays)
            + len(report.stress_tests)
            + (1 if report.resilience_score else 0)
        )

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Continuum Simulation Report — {report.report_id}</title>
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
    <h1>Continuum Simulation Report</h1>
    <div class="score">Score: {report.overall_simulation_score:.1f}%</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>
    <div class="panel">
        <h2>Component Summary</h2>
        <ul>
            <li>Continuity Replays: {len(report.continuity_replays)}</li>
            <li>Constitutional Future Replays: {len(report.constitutional_replays)}</li>
            <li>Ecosystem Survivability Simulations: {len(report.ecosystem_simulations)}</li>
            <li>Governance Immortality Simulations: {len(report.immortality_simulations)}</li>
            <li>Long Horizon Replays: {len(report.horizon_replays)}</li>
            <li>Existential Stress Tests: {len(report.stress_tests)}</li>
            <li>Resilience Score: {'Present' if report.resilience_score else 'Missing'}</li>
            <li><strong>Total Items: {total_items}</strong></li>
        </ul>
    </div>
    <div class="panel"><h2>Summary</h2><p>{report.summary}</p></div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)
