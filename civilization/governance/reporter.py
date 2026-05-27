"""CivilizationGovernanceReporter — exports governance reports in multiple formats."""
from __future__ import annotations

import json
import os
from typing import Optional

from civilization.governance.schemas import CivilizationGovernanceReport


class CivilizationGovernanceReporter:
    """Exports governance reports to JSON, Markdown, HTML, and Grafana dashboard JSON formats."""

    output_dir: str = "operations/reports/output"

    def __init__(self, output_dir: Optional[str] = None):
        if output_dir is not None:
            self.output_dir = output_dir

    def _ensure_output_dir(self):
        """Create the output directory if it does not exist."""
        os.makedirs(self.output_dir, exist_ok=True)

    def export_json(self, report: CivilizationGovernanceReport, filename: str = "governance_report.json") -> str:
        """Export the report as a JSON file.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report.model_dump_json(indent=2))
        return os.path.abspath(filepath)

    def export_markdown(self, report: CivilizationGovernanceReport, filename: str = "governance_report.md") -> str:
        """Export the report as a Markdown file.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)

        lines = [
            "# Civilization Governance Report",
            "",
            f"**Report ID:** {report.report_id}",
            f"**Generated At:** {report.generated_at.isoformat()}",
            f"**Overall Civilization Score:** {report.overall_civilization_score:.2f}",
            "",
            "---",
            "",
        ]

        if report.constitution:
            lines.extend([
                "## Constitution",
                "",
                f"- **Stability Score:** {report.constitution.stability_score:.2f}",
                f"- **Articles:** {len(report.constitution.articles)}",
                f"- **Amendments:** {report.constitution.amendment_count}",
                f"- **Ratified Regions:** {report.constitution.ratified_regions}",
                f"- **Active:** {report.constitution.is_active}",
                f"- **Lineage Hash:** {report.constitution.lineage_hash}",
                "",
            ])

        if report.ethics_lattice:
            lines.extend([
                "## Ethics Lattice",
                "",
                f"- **Coverage:** {report.ethics_lattice.ethical_coverage_pct:.2f}%",
                f"- **Stability:** {report.ethics_lattice.lattice_stability:.2f}",
                "",
            ])

        if report.autonomous_laws:
            lines.append("## Autonomous Laws")
            lines.append("")
            for law in report.autonomous_laws:
                lines.append(f"- **{law.law_name}** ({law.jurisdiction}): {law.enforcement_status}")
            lines.append("")

        if report.treaties:
            lines.append("## Treaties")
            lines.append("")
            for treaty in report.treaties:
                lines.append(f"- Regions: {', '.join(treaty.participating_regions)} — Probability: {treaty.agreement_probability:.2f}%")
            lines.append("")

        if report.harmonizations:
            lines.append("## Policy Harmonizations")
            lines.append("")
            for harm in report.harmonizations:
                lines.append(f"- Score: {harm.harmonization_score:.2f} — Resolved: {harm.conflict_resolved}")
            lines.append("")

        if report.negotiations:
            lines.append("## Inter-Region Negotiations")
            lines.append("")
            for neg in report.negotiations:
                lines.append(f"- {neg.region_a} ↔ {neg.region_b}: {neg.resolution_status}")
            lines.append("")

        if report.ledger_records:
            lines.append("## Ledger Records")
            lines.append("")
            for rec in report.ledger_records:
                lines.append(f"- [{rec.entry_type}] Hash: {rec.content_hash[:16]}...")
            lines.append("")

        lines.append("---")
        lines.append(f"*Summary: {report.summary}*")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return os.path.abspath(filepath)

    def export_html(self, report: CivilizationGovernanceReport, filename: str = "governance_report.html") -> str:
        """Export the report as an HTML file.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)

        laws_html = ""
        for law in report.autonomous_laws:
            laws_html += f"<li><strong>{law.law_name}</strong> ({law.jurisdiction}): {law.enforcement_status}</li>"

        treaty_html = ""
        for treaty in report.treaties:
            treaty_html += f"<li>Regions: {', '.join(treaty.participating_regions)} — Probability: {treaty.agreement_probability:.2f}%</li>"

        harm_html = ""
        for harm in report.harmonizations:
            harm_html += f"<li>Score: {harm.harmonization_score:.2f} — Resolved: {harm.conflict_resolved}</li>"

        neg_html = ""
        for neg in report.negotiations:
            neg_html += f"<li>{neg.region_a} ↔ {neg.region_b}: {neg.resolution_status}</li>"

        ledger_html = ""
        for rec in report.ledger_records:
            ledger_html += f"<li>[{rec.entry_type}] Hash: {rec.content_hash[:16]}...</li>"

        stability_score = 0.0
        if report.constitution:
            stability_score = report.constitution.stability_score

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Civilization Governance Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 2em; }}
        h1 {{ color: #2c3e50; }}
        .score {{ font-size: 2em; color: #27ae60; }}
        table {{ border-collapse: collapse; width: 100%; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #2c3e50; color: white; }}
    </style>
</head>
<body>
    <h1>Civilization Governance Report</h1>
    <p><strong>Report ID:</strong> {report.report_id}</p>
    <p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>
    <p><strong>Overall Civilization Score:</strong> <span class="score">{report.overall_civilization_score:.2f}</span></p>
    <hr>
    <h2>Constitution</h2>
    <p>Stability Score: {stability_score:.2f}</p>
    <h2>Autonomous Laws</h2>
    <ul>{laws_html}</ul>
    <h2>Treaties</h2>
    <ul>{treaty_html}</ul>
    <h2>Policy Harmonizations</h2>
    <ul>{harm_html}</ul>
    <h2>Inter-Region Negotiations</h2>
    <ul>{neg_html}</ul>
    <h2>Ledger Records</h2>
    <ul>{ledger_html}</ul>
    <hr>
    <p><em>Summary: {report.summary}</em></p>
</body>
</html>"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
        return os.path.abspath(filepath)

    def export_grafana_json(self, report: CivilizationGovernanceReport, filename: str = "governance_grafana.json") -> str:
        """Export the report as a Grafana dashboard JSON definition.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)

        panels = [
            {
                "title": "Overall Civilization Score",
                "type": "gauge",
                "value": report.overall_civilization_score,
                "max": 100,
            }
        ]

        if report.constitution:
            panels.append({
                "title": "Constitution Stability",
                "type": "gauge",
                "value": report.constitution.stability_score,
                "max": 100,
            })

        if report.ethics_lattice:
            panels.append({
                "title": "Ethics Coverage",
                "type": "gauge",
                "value": report.ethics_lattice.ethical_coverage_pct,
                "max": 100,
            })
            panels.append({
                "title": "Ethics Lattice Stability",
                "type": "gauge",
                "value": report.ethics_lattice.lattice_stability,
                "max": 100,
            })

        dashboard = {
            "dashboard": {
                "title": f"Civilization Governance — {report.report_id}",
                "panels": panels,
            }
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(dashboard, f, indent=2)
        return os.path.abspath(filepath)
