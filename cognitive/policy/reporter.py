"""cognitive/policy/reporter — JSON, MD, HTML export for policy intelligence reports"""

from __future__ import annotations

import json
from pathlib import Path

from cognitive.policy.schemas import PolicyIntelligenceReport


class PolicyIntelligenceReporter:
    """Exports policy intelligence reports in JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # JSON
    # ------------------------------------------------------------------

    def export_json(self, report: PolicyIntelligenceReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    # ------------------------------------------------------------------
    # Markdown
    # ------------------------------------------------------------------

    def export_markdown(self, report: PolicyIntelligenceReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Policy Intelligence Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Policy Health:** {report.overall_policy_health:.1f}%")
        lines.append("")

        # Reasoning Records
        if report.reasoning_records:
            lines.append("## Policy Reasoning")
            lines.append("| Policy | Conclusion | Confidence | Signature |")
            lines.append("|--------|-----------|------------|-----------|")
            for r in report.reasoning_records:
                lines.append(f"| {r.policy_ref} | {r.conclusion[:60]} | {r.confidence:.1f}% | {r.signature[:16]} |")
            lines.append("")

        # Conflict Analyses
        if report.conflict_analyses:
            lines.append("## Policy Conflicts")
            lines.append("| Policies | Type | Severity |")
            lines.append("|----------|------|----------|")
            for c in report.conflict_analyses:
                policies_str = " vs ".join(c.conflicting_policies)
                lines.append(f"| {policies_str} | {c.conflict_type} | {c.severity} |")
            lines.append("")

        # Propagation Simulations
        if report.propagation_simulations:
            lines.append("## Propagation Simulations")
            for ps in report.propagation_simulations:
                lines.append(f"- **{ps.source_policy}**: impact={ps.estimated_impact_score:.1f}, depth={ps.propagation_depth}, affected={len(ps.affected_regions)} regions")
            lines.append("")

        # Governance Impacts
        if report.governance_impacts:
            lines.append("## Governance Impact Analyses")
            for gi in report.governance_impacts:
                lines.append(f"- **{gi.policy_change}**: risk +{gi.risk_increase_pct:.1f}%, compliance shift={gi.compliance_shift:+.1f}%, domains={len(gi.affected_domains)}")
            lines.append("")

        # Semantic Validations
        if report.semantic_validations:
            lines.append("## Semantic Validations")
            lines.append("| Policy | Valid | Errors | Warnings |")
            lines.append("|--------|-------|--------|----------|")
            for sv in report.semantic_validations:
                lines.append(f"| {sv.policy_ref} | {sv.valid} | {len(sv.semantic_errors)} | {len(sv.warnings)} |")
            lines.append("")

        # Dependency Graphs
        if report.dependency_graphs:
            lines.append("## Dependency Graphs")
            for dg in report.dependency_graphs:
                lines.append(f"- **Nodes:** {len(dg.nodes)}, **Edges:** {len(dg.edges)}, **Roots:** {len(dg.root_policies)}, **Cycles:** {len(dg.cyclic_dependencies)}")
            lines.append("")

        # Summary
        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    # ------------------------------------------------------------------
    # HTML
    # ------------------------------------------------------------------

    def export_html(self, report: PolicyIntelligenceReport) -> str:
        path = self.output_dir / f"{report.report_id}.html"

        health_color = "green" if report.overall_policy_health >= 80 else "orange" if report.overall_policy_health >= 50 else "red"

        reasoning_rows = ""
        for r in report.reasoning_records:
            reasoning_rows += (
                f"<tr><td>{r.policy_ref}</td><td>{r.conclusion[:80]}</td>"
                f"<td>{r.confidence:.1f}%</td><td>{r.signature[:16]}</td></tr>"
            )

        conflict_rows = ""
        for c in report.conflict_analyses:
            conflict_rows += (
                f"<tr><td>{' vs '.join(c.conflicting_policies)}</td>"
                f"<td>{c.conflict_type}</td><td>{c.severity}</td></tr>"
            )

        validation_rows = ""
        for sv in report.semantic_validations:
            color = "green" if sv.valid else "red"
            validation_rows += (
                f"<tr><td>{sv.policy_ref}</td><td style='color:{color}'>{sv.valid}</td>"
                f"<td>{len(sv.semantic_errors)}</td><td>{len(sv.warnings)}</td></tr>"
            )

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Policy Intelligence Report — {report.report_id}</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }}
        h1 {{ color: #333; }}
        .health {{ font-size: 48px; font-weight: bold; color: {health_color}; }}
        .panel {{ margin: 20px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #fff; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background: #f0f0f0; }}
    </style>
</head>
<body>
    <h1>Policy Intelligence Report</h1>
    <div class="health">{report.overall_policy_health:.1f}%</div>
    <p>Report ID: {report.report_id} | Generated: {report.generated_at.isoformat()}</p>

    <div class="panel">
        <h2>Policy Reasoning ({len(report.reasoning_records)})</h2>
        <table><tr><th>Policy</th><th>Conclusion</th><th>Confidence</th><th>Signature</th></tr>{reasoning_rows}</table>
    </div>

    <div class="panel">
        <h2>Policy Conflicts ({len(report.conflict_analyses)})</h2>
        <table><tr><th>Policies</th><th>Type</th><th>Severity</th></tr>{conflict_rows}</table>
    </div>

    <div class="panel">
        <h2>Semantic Validations ({len(report.semantic_validations)})</h2>
        <table><tr><th>Policy</th><th>Valid</th><th>Errors</th><th>Warnings</th></tr>{validation_rows}</table>
    </div>

    <div class="panel">
        <h2>Summary</h2>
        <p>{report.summary}</p>
    </div>
</body>
</html>"""
        path.write_text(html, encoding="utf-8")
        return str(path)
