from __future__ import annotations

import json
import os
from typing import Any

from constitutional.metagovernance.schemas import MetaGovernanceReport


class MetaGovernanceReporter:
    """Reporter for generating JSON, Markdown, and HTML meta-governance reports.

    Serializes MetaGovernanceReport instances into three output formats,
    writing files to a configurable output directory.
    """

    def __init__(
        self,
        report: MetaGovernanceReport,
        output_dir: str | None = None,
    ) -> None:
        self.report = report
        self.output_dir = output_dir or "metagovernance_reports"

    def _ensure_output_dir(self) -> str:
        os.makedirs(self.output_dir, exist_ok=True)
        return self.output_dir

    def _report_dict(self) -> dict[str, Any]:
        return self.report.model_dump(mode="json")

    def export_json(self, filename: str | None = None) -> str:
        output_dir = self._ensure_output_dir()
        if filename is None:
            filename = (
                f"metagovernance_report_{self.report.report_id}.json"
            )
        filepath = os.path.join(output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(self._report_dict(), f, indent=2, default=str)
        return filepath

    def export_markdown(self, filename: str | None = None) -> str:
        output_dir = self._ensure_output_dir()
        if filename is None:
            filename = (
                f"metagovernance_report_{self.report.report_id}.md"
            )
        filepath = os.path.join(output_dir, filename)

        r = self.report
        lines: list[str] = [
            "# Meta-Governance Assessment Report",
            "",
            f"**Report ID:** {r.report_id}",
            f"**Generated At:** {r.generated_at.isoformat()}",
            f"**Overall Meta-Governance Score:** {r.overall_metagovernance_score:.4f}",
            "",
            "## Summary",
            "",
            r.summary,
            "",
            "## Components",
            "",
        ]

        # Self-Evolving Meta
        if r.self_evolving_meta is not None:
            sem = r.self_evolving_meta
            lines.extend([
                "### Self-Evolving Meta-Constitution",
                "",
                "| Metric | Value |",
                "|--------|-------|",
                f"| Meta ID | {sem.meta_id} |",
                f"| Evolution Generations | {sem.evolution_generations} |",
                f"| Self-Modification Count | {sem.self_modification_count} |",
                f"| Evolution Stability | {sem.evolution_stability:.4f} |",
                f"| Meta-Adaptation Score | {sem.meta_adaptation_score:.4f} |",
                "",
            ])

        # Constitutional Transcendence
        if r.constitutional_transcendence is not None:
            ct = r.constitutional_transcendence
            stages_str = ", ".join(ct.transcendence_stages)
            lines.extend([
                "### Constitutional Transcendence",
                "",
                "| Metric | Value |",
                "|--------|-------|",
                f"| Transcendence ID | {ct.transcendence_id} |",
                f"| Stages | {stages_str} |",
                f"| Current Stage | {ct.current_stage} |",
                f"| Transcendence Progress | {ct.transcendence_progress:.4f} |",
                f"| Transcendence Integrity | {ct.transcendence_integrity:.4f} |",
                "",
            ])

        # Recursive Inheritance
        if r.recursive_inheritance is not None:
            ri = r.recursive_inheritance
            lines.extend([
                "### Recursive Governance Inheritance",
                "",
                "| Metric | Value |",
                "|--------|-------|",
                f"| Inheritance ID | {ri.inheritance_id} |",
                f"| Ancestor Constitutions | {len(ri.ancestor_constitutions)} entries |",
                f"| Recursion Depth | {ri.recursion_depth} |",
                f"| Inheritance Fidelity | {ri.inheritance_fidelity:.4f} |",
                f"| Recursive Stability | {ri.recursive_stability:.4f} |",
                "",
            ])

        # Immortality Replay
        if r.immortality_replay is not None:
            ir = r.immortality_replay
            lines.extend([
                "### Constitutional Immortality Replay",
                "",
                "| Metric | Value |",
                "|--------|-------|",
                f"| Replay ID | {ir.replay_id} |",
                f"| Original Meta Hash | `{ir.original_meta_hash}` |",
                f"| Replay Steps | {len(ir.replay_steps)} steps |",
                f"| Replay Fidelity | {ir.replay_fidelity:.4f} |",
                f"| Immortality Verified | {ir.immortality_verified} |",
                "",
            ])

        # Amendment Survivability
        if r.amendment_survivability is not None:
            asm = r.amendment_survivability
            lines.extend([
                "### Amendment Survivability Model",
                "",
                "| Metric | Value |",
                "|--------|-------|",
                f"| Survivability ID | {asm.survivability_id} |",
                f"| Scenarios | {len(asm.amendment_scenarios)} scenarios |",
                f"| Survival Probability | {asm.survival_probability:.4f} |",
                f"| Extinction Risk | {asm.extinction_risk:.4f} |",
                f"| Robustness Index | {asm.robustness_index:.4f} |",
                "",
            ])

        # Governance Continuity
        if r.governance_continuity is not None:
            gc = r.governance_continuity
            lines.extend([
                "### Governance Continuity Graph",
                "",
                "| Metric | Value |",
                "|--------|-------|",
                f"| Graph ID | {gc.graph_id} |",
                f"| Nodes | {len(gc.continuity_nodes)} nodes |",
                f"| Edges | {len(gc.continuity_edges)} edges |",
                f"| Graph Density | {gc.graph_density:.4f} |",
                f"| Continuity Path Count | {gc.continuity_path_count} |",
                "",
            ])

        # Constitutional Lineage
        if r.constitutional_lineage is not None:
            cl = r.constitutional_lineage
            lines.extend([
                "### Sovereign Constitutional Lineage",
                "",
                "| Metric | Value |",
                "|--------|-------|",
                f"| Lineage ID | {cl.lineage_id} |",
                f"| Root Constitution | {cl.root_constitution} |",
                f"| Lineage Chain | {cl.lineage_depth} links |",
                f"| Lineage Depth | {cl.lineage_depth} |",
                f"| Lineage Integrity | {cl.lineage_integrity:.4f} |",
                "",
            ])

        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def export_html(self, filename: str | None = None) -> str:
        output_dir = self._ensure_output_dir()
        if filename is None:
            filename = (
                f"metagovernance_report_{self.report.report_id}.html"
            )
        filepath = os.path.join(output_dir, filename)

        r = self.report
        overall = r.overall_metagovernance_score

        if overall >= 0.8:
            score_class = "score-excellent"
        elif overall >= 0.6:
            score_class = "score-good"
        elif overall >= 0.4:
            score_class = "score-moderate"
        else:
            score_class = "score-poor"

        # Build HTML sections as a list of strings
        parts: list[str] = []

        parts.append(
            "<!DOCTYPE html>\n"
            '<html lang="en">\n'
            "<head>\n"
            '<meta charset="UTF-8">\n'
            '<meta name="viewport" content="width=device-width, initial-scale=1.0">\n'
            "<title>Meta-Governance Assessment Report</title>\n"
            "<style>\n"
            "  body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 960px; margin: 0 auto; padding: 20px; color: #333; background: #f5f5f5; }\n"
            "  h1 { color: #1a1a2e; border-bottom: 3px solid #e94560; padding-bottom: 10px; }\n"
            "  h2 { color: #16213e; margin-top: 30px; }\n"
            "  h3 { color: #0f3460; margin-top: 25px; }\n"
            "  .summary { background: #fff; padding: 15px 20px; border-radius: 8px; border-left: 4px solid #e94560; margin: 15px 0; }\n"
            "  .score-badge { display: inline-block; padding: 6px 16px; border-radius: 20px; font-weight: bold; font-size: 1.1em; }\n"
            "  .score-excellent { background: #d4edda; color: #155724; }\n"
            "  .score-good { background: #d1ecf1; color: #0c5460; }\n"
            "  .score-moderate { background: #fff3cd; color: #856404; }\n"
            "  .score-poor { background: #f8d7da; color: #721c24; }\n"
            "  table { width: 100%; border-collapse: collapse; margin: 15px 0; background: #fff; border-radius: 8px; overflow: hidden; box-shadow: 0 1px 4px rgba(0,0,0,0.1); }\n"
            "  th, td { padding: 10px 15px; text-align: left; border-bottom: 1px solid #eee; }\n"
            "  th { background: #16213e; color: #fff; font-weight: 600; }\n"
            "  tr:hover { background: #f8f9fa; }\n"
            "  .card { background: #fff; border-radius: 8px; padding: 15px 20px; margin: 15px 0; box-shadow: 0 1px 4px rgba(0,0,0,0.1); }\n"
            "  .hash { font-family: 'Courier New', monospace; font-size: 0.85em; word-break: break-all; }\n"
            "  .footer { margin-top: 30px; padding-top: 15px; border-top: 1px solid #ddd; color: #888; font-size: 0.85em; }\n"
            "</style>\n"
            "</head>\n"
            "<body>\n"
            "<h1>Meta-Governance Assessment Report</h1>\n"
        )

        # Header card
        parts.append(
            '<div class="card">\n'
            f"<p><strong>Report ID:</strong> {r.report_id}</p>\n"
            f"<p><strong>Generated At:</strong> {r.generated_at.isoformat()}</p>\n"
            f'<p><strong>Overall Meta-Governance Score:</strong> '
            f'<span class="score-badge {score_class}">{overall:.4f}</span></p>\n'
            "</div>\n"
        )

        # Summary
        parts.append(
            '<div class="summary">\n'
            "<h2>Summary</h2>\n"
            f"<p>{r.summary}</p>\n"
            "</div>\n"
        )

        parts.append("<h2>Components</h2>\n")

        # Self-Evolving Meta
        sem = r.self_evolving_meta
        if sem is not None:
            sem_stability = (sem.evolution_stability if sem else 0.0)
            sem_adaptation = (sem.meta_adaptation_score if sem else 0.0)
            parts.append(
                '<div class="card">\n'
                "<h3>Self-Evolving Meta-Constitution</h3>\n"
                "<table>\n"
                "<tr><th>Metric</th><th>Value</th></tr>\n"
                f"<tr><td>Meta ID</td><td>{sem.meta_id}</td></tr>\n"
                f"<tr><td>Evolution Generations</td><td>{sem.evolution_generations}</td></tr>\n"
                f"<tr><td>Self-Modification Count</td><td>{sem.self_modification_count}</td></tr>\n"
                f"<tr><td>Evolution Stability</td><td>{sem_stability:.4f}</td></tr>\n"
                f"<tr><td>Meta-Adaptation Score</td><td>{sem_adaptation:.4f}</td></tr>\n"
                "</table>\n"
                "</div>\n"
            )

        # Constitutional Transcendence
        ct = r.constitutional_transcendence
        if ct is not None:
            ct_progress = (ct.transcendence_progress if ct else 0.0)
            ct_integrity = (ct.transcendence_integrity if ct else 0.0)
            ct_stages = ", ".join(ct.transcendence_stages) if ct else ""
            parts.append(
                '<div class="card">\n'
                "<h3>Constitutional Transcendence</h3>\n"
                "<table>\n"
                "<tr><th>Metric</th><th>Value</th></tr>\n"
                f"<tr><td>Transcendence ID</td><td>{ct.transcendence_id}</td></tr>\n"
                f"<tr><td>Stages</td><td>{ct_stages}</td></tr>\n"
                f"<tr><td>Current Stage</td><td>{ct.current_stage}</td></tr>\n"
                f"<tr><td>Transcendence Progress</td><td>{ct_progress:.4f}</td></tr>\n"
                f"<tr><td>Transcendence Integrity</td><td>{ct_integrity:.4f}</td></tr>\n"
                "</table>\n"
                "</div>\n"
            )

        # Recursive Inheritance
        ri = r.recursive_inheritance
        if ri is not None:
            ri_fidelity = (ri.inheritance_fidelity if ri else 0.0)
            ri_stability = (ri.recursive_stability if ri else 0.0)
            parts.append(
                '<div class="card">\n'
                "<h3>Recursive Governance Inheritance</h3>\n"
                "<table>\n"
                "<tr><th>Metric</th><th>Value</th></tr>\n"
                f"<tr><td>Inheritance ID</td><td>{ri.inheritance_id}</td></tr>\n"
                f"<tr><td>Ancestor Constitutions</td><td>{len(ri.ancestor_constitutions)} entries</td></tr>\n"
                f"<tr><td>Recursion Depth</td><td>{ri.recursion_depth}</td></tr>\n"
                f"<tr><td>Inheritance Fidelity</td><td>{ri_fidelity:.4f}</td></tr>\n"
                f"<tr><td>Recursive Stability</td><td>{ri_stability:.4f}</td></tr>\n"
                "</table>\n"
                "</div>\n"
            )

        # Immortality Replay
        ir = r.immortality_replay
        if ir is not None:
            ir_fidelity = (ir.replay_fidelity if ir else 0.0)
            parts.append(
                '<div class="card">\n'
                "<h3>Constitutional Immortality Replay</h3>\n"
                "<table>\n"
                "<tr><th>Metric</th><th>Value</th></tr>\n"
                f"<tr><td>Replay ID</td><td>{ir.replay_id}</td></tr>\n"
                f'<tr><td>Original Meta Hash</td><td><code class="hash">{ir.original_meta_hash}</code></td></tr>\n'
                f"<tr><td>Replay Steps</td><td>{len(ir.replay_steps)} steps</td></tr>\n"
                f"<tr><td>Replay Fidelity</td><td>{ir_fidelity:.4f}</td></tr>\n"
                f"<tr><td>Immortality Verified</td><td>{ir.immortality_verified}</td></tr>\n"
                "</table>\n"
                "</div>\n"
            )

        # Amendment Survivability
        asm = r.amendment_survivability
        if asm is not None:
            asm_survival = (asm.survival_probability if asm else 0.0)
            asm_extinction = (asm.extinction_risk if asm else 0.0)
            asm_robustness = (asm.robustness_index if asm else 0.0)
            parts.append(
                '<div class="card">\n'
                "<h3>Amendment Survivability Model</h3>\n"
                "<table>\n"
                "<tr><th>Metric</th><th>Value</th></tr>\n"
                f"<tr><td>Survivability ID</td><td>{asm.survivability_id}</td></tr>\n"
                f"<tr><td>Scenarios</td><td>{len(asm.amendment_scenarios)} scenarios</td></tr>\n"
                f"<tr><td>Survival Probability</td><td>{asm_survival:.4f}</td></tr>\n"
                f"<tr><td>Extinction Risk</td><td>{asm_extinction:.4f}</td></tr>\n"
                f"<tr><td>Robustness Index</td><td>{asm_robustness:.4f}</td></tr>\n"
                "</table>\n"
                "</div>\n"
            )

        # Governance Continuity
        gc = r.governance_continuity
        if gc is not None:
            gc_density = (gc.graph_density if gc else 0.0)
            parts.append(
                '<div class="card">\n'
                "<h3>Governance Continuity Graph</h3>\n"
                "<table>\n"
                "<tr><th>Metric</th><th>Value</th></tr>\n"
                f"<tr><td>Graph ID</td><td>{gc.graph_id}</td></tr>\n"
                f"<tr><td>Nodes</td><td>{len(gc.continuity_nodes)} nodes</td></tr>\n"
                f"<tr><td>Edges</td><td>{len(gc.continuity_edges)} edges</td></tr>\n"
                f"<tr><td>Graph Density</td><td>{gc_density:.4f}</td></tr>\n"
                f"<tr><td>Continuity Path Count</td><td>{gc.continuity_path_count}</td></tr>\n"
                "</table>\n"
                "</div>\n"
            )

        # Constitutional Lineage
        cl = r.constitutional_lineage
        if cl is not None:
            cl_integrity = (cl.lineage_integrity if cl else 0.0)
            parts.append(
                '<div class="card">\n'
                "<h3>Sovereign Constitutional Lineage</h3>\n"
                "<table>\n"
                "<tr><th>Metric</th><th>Value</th></tr>\n"
                f"<tr><td>Lineage ID</td><td>{cl.lineage_id}</td></tr>\n"
                f"<tr><td>Root Constitution</td><td>{cl.root_constitution}</td></tr>\n"
                f"<tr><td>Lineage Chain</td><td>{cl.lineage_depth} links</td></tr>\n"
                f"<tr><td>Lineage Depth</td><td>{cl.lineage_depth}</td></tr>\n"
                f"<tr><td>Lineage Integrity</td><td>{cl_integrity:.4f}</td></tr>\n"
                "</table>\n"
                "</div>\n"
            )

        # Footer
        parts.append(
            '<div class="footer">\n'
            f"<p>Generated by MetaGovernanceReporter v1.0.0 | Report ID: {r.report_id}</p>\n"
            "</div>\n"
            "</body>\n"
            "</html>"
        )

        html_content = "".join(parts)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html_content)
        return filepath
