"""reporter.py — MetaCivilizationSimulationReporter for file-based export."""

from __future__ import annotations

import json
import os
from typing import Optional

from simulation.metacivilization.schemas import MetaCivilizationSimulationReport


class MetaCivilizationSimulationReporter:
    """File-based reporter for meta-civilization simulation reports.

    Supports JSON, Markdown, and HTML export formats.
    """

    __version__: str = "1.0.0"

    def __init__(self, output_dir: str | None = None) -> None:
        self._output_dir = output_dir or os.path.join(os.getcwd(), "simulation_output")
        os.makedirs(self._output_dir, exist_ok=True)

    def export_json(self, report: MetaCivilizationSimulationReport, filename: str | None = None) -> str:
        if filename is None:
            filename = f"{report.report_id}.json"
        filepath = os.path.join(self._output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report.model_dump(mode="json"), f, indent=2, ensure_ascii=False, default=str)
        return filepath

    def export_markdown(self, report: MetaCivilizationSimulationReport, filename: str | None = None) -> str:
        if filename is None:
            filename = f"{report.report_id}.md"
        filepath = os.path.join(self._output_dir, filename)

        tcr = report.transcendent_civilization_replay
        cis = report.constitutional_immortality
        mgf = report.meta_governance_future
        cir = report.civilization_inheritance
        ldc = report.long_horizon_continuity
        sss = report.sovereignty_survivability
        trs = report.transcendence_resilience

        lines: list[str] = []
        lines.append(f"# MetaCivilization Simulation Report")
        lines.append(f"")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated At:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Score:** {(report.overall_simulation_score):.4f}")
        lines.append(f"")
        lines.append(f"## Summary")
        lines.append(f"{report.summary}")
        lines.append(f"")
        lines.append(f"## Replay Results")
        lines.append(f"")

        # Transcendent Civilization Replay
        lines.append(f"### Transcendent Civilization Replay")
        lines.append(f"- **Integrity:** {(tcr.replay_integrity if tcr else 0.0):.2f}")
        lines.append(f"- **Snapshots:** {len(tcr.replay_sequence) if tcr else 0}")
        lines.append(f"- **Determinism Verified:** {tcr.determinism_verified if tcr else False}")
        hash_val = tcr.civilization_snapshot_hash if tcr else ""
        lines.append(f"- **Snapshot Hash:** {hash_val[:16] if hash_val else 'N/A'}")
        lines.append(f"")

        # Constitutional Immortality Simulation
        lines.append(f"### Constitutional Immortality Simulation")
        lines.append(f"- **Fidelity:** {(cis.simulation_fidelity if cis else 0.0):.2f}")
        lines.append(f"- **Scenarios:** {len(cis.immortality_scenarios) if cis else 0}")
        lines.append(f"- **Steps:** {cis.simulation_steps if cis else 0}")
        lines.append(f"- **Probability:** {(cis.immortality_probability if cis else 0.0):.2f}")
        lines.append(f"")

        # Meta-Governance Future Model
        lines.append(f"### Meta-Governance Future Model")
        lines.append(f"- **Confidence:** {(mgf.model_confidence if mgf else 0.0):.2f}")
        lines.append(f"- **Trajectories:** {len(mgf.governance_trajectories) if mgf else 0}")
        lines.append(f"- **Branching Factor:** {mgf.branching_factor if mgf else 0}")
        lines.append(f"- **Horizon (years):** {(mgf.horizon_coverage_years if mgf else 0.0):.2f}")
        lines.append(f"")

        # Civilization Inheritance Replay
        lines.append(f"### Civilization Inheritance Replay")
        lines.append(f"- **Accuracy:** {(cir.replay_accuracy if cir else 0.0):.2f}")
        lines.append(f"- **Chain Depth:** {len(cir.inheritance_chain) if cir else 0}")
        lines.append(f"- **Inheritance Depth:** {cir.inheritance_depth if cir else 0}")
        lines.append(f"- **Lineage Preserved:** {cir.lineage_preserved if cir else False}")
        lines.append(f"")

        # Long-Horizon Deterministic Continuity
        lines.append(f"### Long-Horizon Deterministic Continuity")
        lines.append(f"- **Determinism Score:** {(ldc.determinism_score if ldc else 0.0):.2f}")
        lines.append(f"- **Timeline Steps:** {len(ldc.horizon_timeline) if ldc else 0}")
        hash_val2 = ldc.continuity_state_hash if ldc else ""
        lines.append(f"- **State Hash:** {hash_val2[:16] if hash_val2 else 'N/A'}")
        lines.append(f"- **Horizon Verified:** {ldc.horizon_verified if ldc else False}")
        lines.append(f"")

        # Sovereignty Survivability Stress Test
        lines.append(f"### Sovereignty Survivability Stress Test")
        lines.append(f"- **Resilience Index:** {(sss.stress_resilience_index if sss else 0.0):.2f}")
        lines.append(f"- **Scenarios:** {len(sss.stress_scenarios) if sss else 0}")
        lines.append(f"- **Breaking Point:** {sss.breaking_point_detected if sss else False}")
        lines.append(f"- **Recovery Potential:** {(sss.recovery_potential if sss else 0.0):.2f}")
        lines.append(f"")

        # Transcendence Resilience Score
        lines.append(f"### Transcendence Resilience Score")
        lines.append(f"- **Overall Resilience:** {(trs.overall_transcendence_resilience if trs else 0.0):.2f}")
        lines.append(f"- **Capacity:** {(trs.transcendence_capacity if trs else 0.0):.2f}")
        lines.append(f"- **Adaptation Velocity:** {(trs.adaptation_velocity if trs else 0.0):.2f}")
        lines.append(f"- **Recovery Readiness:** {(trs.recovery_readiness if trs else 0.0):.2f}")
        lines.append(f"")

        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def export_html(self, report: MetaCivilizationSimulationReport, filename: str | None = None) -> str:
        if filename is None:
            filename = f"{report.report_id}.html"
        filepath = os.path.join(self._output_dir, filename)

        tcr = report.transcendent_civilization_replay
        cis = report.constitutional_immortality
        mgf = report.meta_governance_future
        cir = report.civilization_inheritance
        ldc = report.long_horizon_continuity
        sss = report.sovereignty_survivability
        trs = report.transcendence_resilience

        html_parts: list[str] = []
        html_parts.append("<!DOCTYPE html>")
        html_parts.append('<html lang="en">')
        html_parts.append("<head>")
        html_parts.append('  <meta charset="UTF-8">')
        html_parts.append("  <title>MetaCivilization Simulation Report</title>")
        html_parts.append("  <style>")
        html_parts.append("    body { font-family: Arial, sans-serif; margin: 2em; }")
        html_parts.append("    table { border-collapse: collapse; width: 100%; margin-bottom: 2em; }")
        html_parts.append("    th, td { border: 1px solid #ccc; padding: 8px; text-align: left; }")
        html_parts.append("    th { background: #f5f5f5; }")
        html_parts.append("    h2 { border-bottom: 2px solid #333; padding-bottom: 4px; }")
        html_parts.append("  </style>")
        html_parts.append("</head>")
        html_parts.append("<body>")
        html_parts.append("  <h1>MetaCivilization Simulation Report</h1>")
        html_parts.append(f"  <p><strong>Report ID:</strong> {report.report_id}</p>")
        html_parts.append(f"  <p><strong>Generated:</strong> {report.generated_at.isoformat()}</p>")
        html_parts.append(f"  <p><strong>Overall Score:</strong> {(report.overall_simulation_score):.4f}</p>")
        html_parts.append(f"  <p>{report.summary}</p>")

        def _add_replay_table(title: str, rows: list[tuple[str, str]]) -> None:
            html_parts.append(f"  <h2>{title}</h2>")
            html_parts.append("  <table>")
            html_parts.append("    <tr><th>Metric</th><th>Value</th></tr>")
            for label, value in rows:
                html_parts.append(f"    <tr><td>{label}</td><td>{value}</td></tr>")
            html_parts.append("  </table>")

        _add_replay_table("Transcendent Civilization Replay", [
            ("Integrity", f"{(tcr.replay_integrity if tcr else 0.0):.2f}"),
            ("Snapshots", str(len(tcr.replay_sequence) if tcr else 0)),
            ("Determinism Verified", str(tcr.determinism_verified if tcr else False)),
            ("Snapshot Hash", (tcr.civilization_snapshot_hash if tcr else "N/A")[:16]),
        ])

        _add_replay_table("Constitutional Immortality Simulation", [
            ("Fidelity", f"{(cis.simulation_fidelity if cis else 0.0):.2f}"),
            ("Scenarios", str(len(cis.immortality_scenarios) if cis else 0)),
            ("Steps", str(cis.simulation_steps if cis else 0)),
            ("Probability", f"{(cis.immortality_probability if cis else 0.0):.2f}"),
        ])

        _add_replay_table("Meta-Governance Future Model", [
            ("Confidence", f"{(mgf.model_confidence if mgf else 0.0):.2f}"),
            ("Trajectories", str(len(mgf.governance_trajectories) if mgf else 0)),
            ("Branching Factor", str(mgf.branching_factor if mgf else 0)),
            ("Horizon (years)", f"{(mgf.horizon_coverage_years if mgf else 0.0):.2f}"),
        ])

        _add_replay_table("Civilization Inheritance Replay", [
            ("Accuracy", f"{(cir.replay_accuracy if cir else 0.0):.2f}"),
            ("Chain Depth", str(len(cir.inheritance_chain) if cir else 0)),
            ("Inheritance Depth", str(cir.inheritance_depth if cir else 0)),
            ("Lineage Preserved", str(cir.lineage_preserved if cir else False)),
        ])

        _add_replay_table("Long-Horizon Deterministic Continuity", [
            ("Determinism Score", f"{(ldc.determinism_score if ldc else 0.0):.2f}"),
            ("Timeline Steps", str(len(ldc.horizon_timeline) if ldc else 0)),
            ("State Hash", (ldc.continuity_state_hash if ldc else "N/A")[:16]),
            ("Horizon Verified", str(ldc.horizon_verified if ldc else False)),
        ])

        _add_replay_table("Sovereignty Survivability Stress Test", [
            ("Resilience Index", f"{(sss.stress_resilience_index if sss else 0.0):.2f}"),
            ("Scenarios", str(len(sss.stress_scenarios) if sss else 0)),
            ("Breaking Point", str(sss.breaking_point_detected if sss else False)),
            ("Recovery Potential", f"{(sss.recovery_potential if sss else 0.0):.2f}"),
        ])

        _add_replay_table("Transcendence Resilience Score", [
            ("Overall Resilience", f"{(trs.overall_transcendence_resilience if trs else 0.0):.2f}"),
            ("Capacity", f"{(trs.transcendence_capacity if trs else 0.0):.2f}"),
            ("Adaptation Velocity", f"{(trs.adaptation_velocity if trs else 0.0):.2f}"),
            ("Recovery Readiness", f"{(trs.recovery_readiness if trs else 0.0):.2f}"),
        ])

        html_parts.append("</body>")
        html_parts.append("</html>")

        content = "\n".join(html_parts)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath
