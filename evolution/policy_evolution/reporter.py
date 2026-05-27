from __future__ import annotations

"""PolicyEvolutionReporter — exports policy evolution reports to multiple formats."""

import json
import os
from datetime import datetime
from typing import Any

from evolution.policy_evolution.schemas import PolicyEvolutionReport


class PolicyEvolutionReporter:
    """Exports PolicyEvolutionReport to JSON, Markdown, HTML, and Grafana formats.

    The report is passed to each export method, not stored in the constructor.
    """

    def __init__(self, output_dir: str) -> None:
        """Initialize reporter with an output directory.

        Parameters
        ----------
        output_dir : str
            Directory where all exported files will be written.
        """
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def export_json(self, report: PolicyEvolutionReport) -> str:
        """Export report as JSON file.

        Parameters
        ----------
        report : PolicyEvolutionReport

        Returns
        -------
        str
            Path to the exported JSON file.
        """
        filepath = os.path.join(self.output_dir, f"{report.report_id}.json")
        payload = report.model_dump(mode="json")

        # Convert datetime to ISO string for JSON serialization
        if "generated_at" in payload and isinstance(payload["generated_at"], datetime):
            payload["generated_at"] = payload["generated_at"].isoformat()

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, default=str)

        return filepath

    def export_markdown(self, report: PolicyEvolutionReport) -> str:
        """Export report as Markdown file.

        Parameters
        ----------
        report : PolicyEvolutionReport

        Returns
        -------
        str
            Path to the exported Markdown file.
        """
        filepath = os.path.join(self.output_dir, f"{report.report_id}.md")

        lines: list[str] = []
        lines.append(f"# Policy Evolution Report")
        lines.append(f"")
        lines.append(f"**Report ID:** `{report.report_id}`")
        lines.append(f"**Generated At:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Evolution Score:** {report.overall_evolution_score:.2f}")
        lines.append(f"")

        # Safe Mutation
        if report.safe_mutation:
            sm = report.safe_mutation
            lines.append(f"## 1. Provably Safe Mutation")
            lines.append(f"")
            lines.append(f"| Field | Value |")
            lines.append(f"|-------|-------|")
            lines.append(f"| Mutation ID | `{sm.mutation_id}` |")
            lines.append(f"| Safety Score | {sm.safety_score:.4f} |")
            lines.append(f"| Mutation Accepted | {sm.mutation_accepted} |")
            lines.append(f"| Formal Proof Hash | `{sm.formal_proof_hash}` |")
            lines.append(f"")

        # Constitutional Inheritance
        if report.constitutional_inheritance:
            ci = report.constitutional_inheritance
            lines.append(f"## 2. Constitutional Inheritance")
            lines.append(f"")
            lines.append(f"| Field | Value |")
            lines.append(f"|-------|-------|")
            lines.append(f"| Inheritance ID | `{ci.inheritance_id}` |")
            lines.append(f"| Constitutional Fidelity | {ci.constitutional_fidelity:.4f} |")
            lines.append(f"| Violations | {len(ci.inheritance_violations)} |")
            lines.append(f"| Inheritance Hash | `{ci.inheritance_hash}` |")
            lines.append(f"")

        # Conflict Detection
        if report.conflict_detection:
            cd = report.conflict_detection
            lines.append(f"## 3. Conflict Detection")
            lines.append(f"")
            lines.append(f"| Field | Value |")
            lines.append(f"|-------|-------|")
            lines.append(f"| Conflict ID | `{cd.conflict_id}` |")
            lines.append(f"| Conflict Type | {cd.conflict_type} |")
            lines.append(f"| Conflict Severity | {cd.conflict_severity:.4f} |")
            lines.append(f"| Resolution | {cd.resolution_suggestion} |")
            lines.append(f"")

        # Policy Simulation
        if report.policy_simulation:
            ps = report.policy_simulation
            lines.append(f"## 4. Policy Simulation")
            lines.append(f"")
            lines.append(f"| Field | Value |")
            lines.append(f"|-------|-------|")
            lines.append(f"| Simulation ID | `{ps.simulation_id}` |")
            lines.append(f"| Pass Rate | {ps.pass_rate:.4f} |")
            lines.append(f"| Edge Cases Found | {ps.edge_cases_found} |")
            lines.append(f"| Scenarios | {len(ps.simulation_scenarios)} |")
            lines.append(f"")

        # Rollback
        if report.rollback_node:
            rn = report.rollback_node
            lines.append(f"## 5. Rollback Node")
            lines.append(f"")
            lines.append(f"| Field | Value |")
            lines.append(f"|-------|-------|")
            lines.append(f"| Node ID | `{rn.node_id}` |")
            lines.append(f"| Policy Version | {rn.policy_version} |")
            lines.append(f"| Rollback Cost | {rn.rollback_cost:.4f} |")
            lines.append(f"| Safe Rollback | {rn.is_safe_rollback} |")
            lines.append(f"")

        # Lineage
        if report.evolution_lineage:
            el = report.evolution_lineage
            lines.append(f"## 6. Evolution Lineage")
            lines.append(f"")
            lines.append(f"| Field | Value |")
            lines.append(f"|-------|-------|")
            lines.append(f"| Lineage ID | `{el.lineage_id}` |")
            lines.append(f"| Evolution Steps | {el.evolution_steps} |")
            lines.append(f"| Lineage Integrity | {el.lineage_integrity:.4f} |")
            lines.append(f"| Forks | {len(el.fork_points)} |")
            lines.append(f"")

        # Guardrail
        if report.formal_guardrail:
            fg = report.formal_guardrail
            lines.append(f"## 7. Formal Guardrail")
            lines.append(f"")
            lines.append(f"| Field | Value |")
            lines.append(f"|-------|-------|")
            lines.append(f"| Guardrail ID | `{fg.guardrail_id}` |")
            lines.append(f"| Rules | {len(fg.guardrail_rules)} |")
            lines.append(f"| Violations | {fg.violations_detected} |")
            lines.append(f"| Satisfaction | {fg.guardrail_satisfaction:.4f} |")
            lines.append(f"| Enforcement | {fg.enforcement_level} |")
            lines.append(f"")

        # Summary
        lines.append(f"## Summary")
        lines.append(f"")
        lines.append(f"```")
        lines.append(report.summary)
        lines.append(f"```")
        lines.append(f"")

        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)

        return filepath

    def export_html(self, report: PolicyEvolutionReport) -> str:
        """Export report as an HTML file with styled template.

        Parameters
        ----------
        report : PolicyEvolutionReport

        Returns
        -------
        str
            Path to the exported HTML file.
        """
        filepath = os.path.join(self.output_dir, f"{report.report_id}.html")

        sm = report.safe_mutation
        ci = report.constitutional_inheritance
        cd = report.conflict_detection
        ps = report.policy_simulation
        rn = report.rollback_node
        el = report.evolution_lineage
        fg = report.formal_guardrail

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Policy Evolution Report — {report.report_id}</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 2rem; background: #f5f5f5; color: #333; }}
        h1 {{ color: #1a1a2e; border-bottom: 3px solid #16213e; padding-bottom: 0.5rem; }}
        h2 {{ color: #0f3460; margin-top: 2rem; }}
        .meta {{ background: #fff; padding: 1rem; border-radius: 8px; margin-bottom: 1rem; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .card {{ background: #fff; padding: 1rem; border-radius: 8px; margin-bottom: 1rem; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }}
        .score {{ font-size: 2rem; font-weight: bold; }}
        .score-good {{ color: #2ecc71; }}
        .score-warn {{ color: #f39c12; }}
        .score-bad {{ color: #e74c3c; }}
        table {{ width: 100%; border-collapse: collapse; }}
        td, th {{ padding: 0.5rem; text-align: left; border-bottom: 1px solid #eee; }}
        th {{ background: #16213e; color: #fff; }}
        .summary {{ background: #1a1a2e; color: #0f0; padding: 1rem; border-radius: 8px; font-family: monospace; white-space: pre-wrap; }}
        .verdict {{ font-size: 1.2rem; font-weight: bold; padding: 0.5rem 1rem; border-radius: 4px; display: inline-block; }}
        .verdict-deployable {{ background: #2ecc71; color: #fff; }}
        .verdict-conditional {{ background: #f39c12; color: #fff; }}
        .verdict-blocked {{ background: #e74c3c; color: #fff; }}
    </style>
</head>
<body>
    <h1>Policy Evolution Report</h1>
    <div class="meta">
        <strong>Report ID:</strong> {report.report_id}<br>
        <strong>Generated At:</strong> {report.generated_at.isoformat()}<br>
        <strong>Overall Evolution Score:</strong>
        <span class="score {(lambda s: 'score-good' if s >= 0.8 else 'score-warn' if s >= 0.5 else 'score-bad')((report.overall_evolution_score if report else 0.0))}">
            {(report.overall_evolution_score if report else 0.0):.2f}
        </span>
    </div>

    <h2>1. Provably Safe Mutation</h2>
    <div class="card">
        <table>
            <tr><th>Field</th><th>Value</th></tr>
            <tr><td>Mutation ID</td><td>{sm.mutation_id if sm else 'N/A'}</td></tr>
            <tr><td>Original Policy</td><td>{(sm.original_policy[:80] + '...' if sm and len(sm.original_policy) > 80 else (sm.original_policy if sm else 'N/A'))}</td></tr>
            <tr><td>Mutated Policy</td><td>{(sm.mutated_policy[:80] + '...' if sm and len(sm.mutated_policy) > 80 else (sm.mutated_policy if sm else 'N/A'))}</td></tr>
            <tr><td>Safety Score</td><td class="score {(lambda s: 'score-good' if s >= 0.8 else 'score-warn' if s >= 0.5 else 'score-bad')((sm.safety_score if sm else 0.0))}">{(sm.safety_score if sm else 0.0):.4f}</td></tr>
            <tr><td>Mutation Accepted</td><td>{sm.mutation_accepted if sm else False}</td></tr>
            <tr><td>Formal Proof Hash</td><td><code>{sm.formal_proof_hash if sm else 'N/A'}</code></td></tr>
        </table>
    </div>

    <h2>2. Constitutional Inheritance</h2>
    <div class="card">
        <table>
            <tr><th>Field</th><th>Value</th></tr>
            <tr><td>Inheritance ID</td><td>{ci.inheritance_id if ci else 'N/A'}</td></tr>
            <tr><td>Constitutional Fidelity</td><td class="score {(lambda s: 'score-good' if s >= 0.8 else 'score-warn' if s >= 0.5 else 'score-bad')((ci.constitutional_fidelity if ci else 0.0))}">{(ci.constitutional_fidelity if ci else 0.0):.4f}</td></tr>
            <tr><td>Violations</td><td>{len(ci.inheritance_violations) if ci else 0}</td></tr>
            <tr><td>Inheritance Hash</td><td><code>{ci.inheritance_hash if ci else 'N/A'}</code></td></tr>
        </table>
    </div>

    <h2>3. Conflict Detection</h2>
    <div class="card">
        <table>
            <tr><th>Field</th><th>Value</th></tr>
            <tr><td>Conflict ID</td><td>{cd.conflict_id if cd else 'N/A'}</td></tr>
            <tr><td>Conflict Type</td><td>{cd.conflict_type if cd else 'N/A'}</td></tr>
            <tr><td>Conflict Severity</td><td class="score {(lambda s: 'score-good' if s <= 0.2 else 'score-warn' if s <= 0.4 else 'score-bad')((cd.conflict_severity if cd else 0.0))}">{(cd.conflict_severity if cd else 0.0):.4f}</td></tr>
            <tr><td>Resolution Suggestion</td><td>{cd.resolution_suggestion if cd else 'N/A'}</td></tr>
        </table>
    </div>

    <h2>4. Policy Simulation</h2>
    <div class="card">
        <table>
            <tr><th>Field</th><th>Value</th></tr>
            <tr><td>Simulation ID</td><td>{ps.simulation_id if ps else 'N/A'}</td></tr>
            <tr><td>Pass Rate</td><td class="score {(lambda s: 'score-good' if s >= 0.8 else 'score-warn' if s >= 0.5 else 'score-bad')((ps.pass_rate if ps else 0.0))}">{(ps.pass_rate if ps else 0.0):.4f}</td></tr>
            <tr><td>Edge Cases Found</td><td>{(ps.edge_cases_found if ps else 0)}</td></tr>
            <tr><td>Scenarios</td><td>{len(ps.simulation_scenarios) if ps else 0}</td></tr>
        </table>
    </div>

    <h2>5. Rollback Node</h2>
    <div class="card">
        <table>
            <tr><th>Field</th><th>Value</th></tr>
            <tr><td>Node ID</td><td>{rn.node_id if rn else 'N/A'}</td></tr>
            <tr><td>Policy Version</td><td>{rn.policy_version if rn else 'N/A'}</td></tr>
            <tr><td>Rollback Cost</td><td>{(rn.rollback_cost if rn else 0.0):.4f}</td></tr>
            <tr><td>Safe Rollback</td><td>{rn.is_safe_rollback if rn else False}</td></tr>
        </table>
    </div>

    <h2>6. Evolution Lineage</h2>
    <div class="card">
        <table>
            <tr><th>Field</th><th>Value</th></tr>
            <tr><td>Lineage ID</td><td>{el.lineage_id if el else 'N/A'}</td></tr>
            <tr><td>Evolution Steps</td><td>{(el.evolution_steps if el else 0)}</td></tr>
            <tr><td>Lineage Integrity</td><td class="score {(lambda s: 'score-good' if s >= 0.8 else 'score-warn' if s >= 0.5 else 'score-bad')((el.lineage_integrity if el else 0.0))}">{(el.lineage_integrity if el else 0.0):.4f}</td></tr>
            <tr><td>Forks</td><td>{len(el.fork_points) if el else 0}</td></tr>
        </table>
    </div>

    <h2>7. Formal Guardrail</h2>
    <div class="card">
        <table>
            <tr><th>Field</th><th>Value</th></tr>
            <tr><td>Guardrail ID</td><td>{fg.guardrail_id if fg else 'N/A'}</td></tr>
            <tr><td>Rules</td><td>{len(fg.guardrail_rules) if fg else 0}</td></tr>
            <tr><td>Violations</td><td>{(fg.violations_detected if fg else 0)}</td></tr>
            <tr><td>Satisfaction</td><td class="score {(lambda s: 'score-good' if s >= 0.8 else 'score-warn' if s >= 0.5 else 'score-bad')((fg.guardrail_satisfaction if fg else 0.0))}">{(fg.guardrail_satisfaction if fg else 0.0):.4f}</td></tr>
            <tr><td>Enforcement</td><td>{fg.enforcement_level if fg else 'N/A'}</td></tr>
        </table>
    </div>

    <h2>Summary</h2>
    <div class="summary">{report.summary}</div>

    <div style="margin-top: 1rem;">
        <span class="verdict {(lambda s: 'verdict-deployable' if s >= 0.8 else 'verdict-conditional' if s >= 0.5 else 'verdict-blocked')((report.overall_evolution_score if report else 0.0))}">
            {(lambda s: 'DEPLOYABLE' if s >= 0.8 else 'CONDITIONAL' if s >= 0.5 else 'BLOCKED')((report.overall_evolution_score if report else 0.0))}
        </span>
    </div>
</body>
</html>"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)

        return filepath

    def export_grafana(self, report: PolicyEvolutionReport) -> str:
        """Export report as a Grafana dashboard JSON.

        Parameters
        ----------
        report : PolicyEvolutionReport

        Returns
        -------
        str
            Path to the exported Grafana dashboard JSON file.
        """
        filepath = os.path.join(self.output_dir, f"{report.report_id}_grafana.json")

        sm = report.safe_mutation
        ci = report.constitutional_inheritance
        cd = report.conflict_detection
        ps = report.policy_simulation
        rn = report.rollback_node
        el = report.evolution_lineage
        fg = report.formal_guardrail

        def _val(obj: Any, attr: str, default: float = 0.0) -> float:
            if obj is None:
                return default
            return round(getattr(obj, attr, default) * 100, 2)

        panels: list[dict[str, Any]] = [
            {
                "title": "Provably Safe Mutation",
                "type": "gauge",
                "value": round(_val(sm, "safety_score")),
                "max": 100,
            },
            {
                "title": "Constitutional Fidelity",
                "type": "gauge",
                "value": round(_val(ci, "constitutional_fidelity")),
                "max": 100,
            },
            {
                "title": "Conflict Severity (Inverted)",
                "type": "gauge",
                "value": round(100.0 - _val(cd, "conflict_severity")),
                "max": 100,
            },
            {
                "title": "Policy Simulation Pass Rate",
                "type": "gauge",
                "value": round(_val(ps, "pass_rate")),
                "max": 100,
            },
            {
                "title": "Rollback Safety",
                "type": "gauge",
                "value": 100.0 if (rn and rn.is_safe_rollback) else 0.0,
                "max": 100,
            },
            {
                "title": "Lineage Integrity",
                "type": "gauge",
                "value": round(_val(el, "lineage_integrity")),
                "max": 100,
            },
            {
                "title": "Guardrail Satisfaction",
                "type": "gauge",
                "value": round(_val(fg, "guardrail_satisfaction")),
                "max": 100,
            },
            {
                "title": "Overall Evolution Score",
                "type": "gauge",
                "value": round((report.overall_evolution_score if report else 0.0) * 100),
                "max": 100,
            },
        ]

        dashboard: dict[str, Any] = {
            "dashboard": {
                "title": f"Policy Evolution — {report.report_id}",
                "panels": panels,
            }
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(dashboard, f, indent=2)

        return filepath
