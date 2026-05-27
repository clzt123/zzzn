from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any

from cognition.continuum_fabric.schemas import ContinuumFabricReport


__version__: str = "1.0.0"


class ContinuumFabricReporter:
    """Exports a ContinuumFabricReport to JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str) -> None:
        self._output_dir = output_dir
        os.makedirs(self._output_dir, exist_ok=True)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def export_json(self, report: ContinuumFabricReport) -> str:
        """Serialize the report to JSON and write to output_dir."""
        filepath = os.path.join(self._output_dir, f"continuum_fabric_report_{report.report_id}.json")
        data = json.loads(report.model_dump_json())
        data["generated_at"] = report.generated_at.isoformat()
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(data, fh, indent=2, ensure_ascii=False)
        return filepath

    def export_markdown(self, report: ContinuumFabricReport) -> str:
        """Render the report as a Markdown file and write to output_dir."""
        filepath = os.path.join(self._output_dir, f"continuum_fabric_report_{report.report_id}.md")

        lines: list[str] = []
        lines.append("# Continuum Fabric Assessment Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated At:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Continuum Score:** {report.overall_continuum_score:.4f}")
        lines.append("")
        lines.append("## Summary")
        lines.append(report.summary)
        lines.append("")

        sections = [
            ("Recursive Cognition Continuum", report.recursive_cognition),
            ("Meta-Reasoning Persistence", report.meta_reasoning),
            ("Long-Horizon Intelligence Memory", report.long_horizon_memory),
            ("Cognition Continuity Topology", report.cognition_topology),
            ("Semantic Civilization Inheritance", report.semantic_inheritance),
            ("Multi-Generational Cognition Synthesis", report.multi_gen_synthesis),
            ("Autonomous Cognition Stabilization", report.cognition_stabilization),
        ]

        for title, section in sections:
            lines.append(f"## {title}")
            lines.append("")
            if section is not None:
                for field_name, field_value in section.model_dump().items():
                    if field_name.startswith("__"):
                        continue
                    lines.append(f"- **{field_name}:** {field_value}")
            else:
                lines.append("*No data available.*")
            lines.append("")

        with open(filepath, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        return filepath

    def export_html(self, report: ContinuumFabricReport) -> str:
        """Render the report as an HTML page and write to output_dir."""
        filepath = os.path.join(self._output_dir, f"continuum_fabric_report_{report.report_id}.html")

        sections_html_parts: list[str] = []
        sections_config = [
            ("Recursive Cognition Continuum", report.recursive_cognition),
            ("Meta-Reasoning Persistence", report.meta_reasoning),
            ("Long-Horizon Intelligence Memory", report.long_horizon_memory),
            ("Cognition Continuity Topology", report.cognition_topology),
            ("Semantic Civilization Inheritance", report.semantic_inheritance),
            ("Multi-Generational Cognition Synthesis", report.multi_gen_synthesis),
            ("Autonomous Cognition Stabilization", report.cognition_stabilization),
        ]

        for title, section in sections_config:
            rows: list[str] = []
            if section is not None:
                for field_name, field_value in section.model_dump().items():
                    if field_name.startswith("__"):
                        continue
                    rows.append(f"<tr><td>{field_name}</td><td>{field_value}</td></tr>")
            else:
                rows.append('<tr><td colspan="2"><em>No data available.</em></td></tr>')

            sections_html_parts.append(
                f"<h2>{title}</h2><table border='1' cellpadding='4' cellspacing='0'>"
                f"<tr><th>Field</th><th>Value</th></tr>"
                f"{''.join(rows)}"
                f"</table>"
            )

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Continuum Fabric Report - {report.report_id}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; margin: 24px; background: #fafafa; color: #222; }}
h1 {{ border-bottom: 2px solid #333; padding-bottom: 8px; }}
h2 {{ margin-top: 28px; color: #444; }}
table {{ border-collapse: collapse; width: 100%%; margin-bottom: 16px; }}
th, td {{ padding: 8px 12px; text-align: left; }}
th {{ background: #eee; }}
tr:nth-child(even) {{ background: #f9f9f9; }}
</style>
</head>
<body>
<h1>Continuum Fabric Assessment Report</h1>
<p><strong>Report ID:</strong> {report.report_id}</p>
<p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>
<p><strong>Overall Continuum Score:</strong> {report.overall_continuum_score:.4f}</p>
<h2>Summary</h2>
<p>{report.summary}</p>
{''.join(sections_html_parts)}
</body>
</html>"""

        with open(filepath, "w", encoding="utf-8") as fh:
            fh.write(html)
        return filepath
