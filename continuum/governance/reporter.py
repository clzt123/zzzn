"""continuum/governance/reporter.py — ContinuumGovernanceReporter for JSON, Markdown, and HTML exports."""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any

from continuum.governance.schemas import ContinuumGovernanceReport


class ContinuumGovernanceReporter:
    """Exports ContinuumGovernanceReport instances to JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str = ".") -> None:
        self._output_dir: str = output_dir
        os.makedirs(self._output_dir, exist_ok=True)

    @property
    def output_dir(self) -> str:
        """Return the current output directory."""
        return self._output_dir

    def export_json(self, report: ContinuumGovernanceReport) -> str:
        """Export a report to JSON and return the file path."""
        filename: str = f"continuum_governance_{report.report_id}.json"
        filepath: str = os.path.join(self._output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as fh:
            json.dump(report.model_dump(mode="json"), fh, indent=2, default=str)
        return filepath

    def export_markdown(self, report: ContinuumGovernanceReport) -> str:
        """Export a report to Markdown and return the file path."""
        filename: str = f"continuum_governance_{report.report_id}.md"
        filepath: str = os.path.join(self._output_dir, filename)

        lines: list[str] = []
        lines.append("# Continuum Governance Report")
        lines.append("")
        lines.append(f"**Report ID:** `{report.report_id}`")
        lines.append(f"**Generated At:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Continuum Score:** {report.overall_continuum_score:.4f}")
        lines.append("")
        lines.append("---")
        lines.append("")
        lines.append("## Summary")
        lines.append("")
        lines.append(report.summary)
        lines.append("")
        lines.append("---")
        lines.append("")

        def _append_section(
            title: str, schema_obj: Any, fields: list[tuple[str, str]]
        ) -> None:
            lines.append(f"## {title}")
            lines.append("")
            if schema_obj is None:
                lines.append("*No data available.*")
            else:
                for field_name, display_name in fields:
                    value = getattr(schema_obj, field_name, None)
                    if isinstance(value, list):
                        lines.append(
                            f"- **{display_name}:** {', '.join(str(v) for v in value) if value else '*none*'}"
                        )
                    else:
                        lines.append(f"- **{display_name}:** {value}")
            lines.append("")

        _append_section(
            "Inter-Civilization Governance",
            report.inter_governance,
            [
                ("governance_id", "Governance ID"),
                ("connected_civilizations", "Connected Civilizations"),
                ("governance_protocols", "Governance Protocols"),
                ("cross_civilization_policies", "Cross-Civilization Policies"),
                ("federation_strength", "Federation Strength"),
            ],
        )

        _append_section(
            "Autonomous Treaty Federation",
            report.treaty_federation,
            [
                ("federation_id", "Federation ID"),
                ("member_civilizations", "Member Civilizations"),
                ("active_treaties", "Active Treaties"),
                ("federation_cohesion", "Federation Cohesion"),
                ("treaty_compliance_pct", "Treaty Compliance %"),
            ],
        )

        _append_section(
            "Sovereign Continuity Enforcement",
            report.continuity_enforcement,
            [
                ("enforcement_id", "Enforcement ID"),
                ("continuity_rules", "Continuity Rules"),
                ("enforcement_actions", "Enforcement Actions"),
                ("continuity_integrity", "Continuity Integrity"),
                ("violation_count", "Violation Count"),
            ],
        )

        _append_section(
            "Governance Immortality Model",
            report.immortality_model,
            [
                ("immortality_id", "Immortality ID"),
                ("immortality_strategies", "Immortality Strategies"),
                ("projected_survival_years", "Projected Survival (Years)"),
                ("institutional_memory_depth", "Institutional Memory Depth"),
                ("succession_readiness", "Succession Readiness"),
            ],
        )

        _append_section(
            "Constitutional Continuity",
            report.constitutional_continuity,
            [
                ("continuity_id", "Continuity ID"),
                ("amendment_chain", "Amendment Chain"),
                ("constitutional_lineage_hash", "Lineage Hash"),
                ("continuity_generation", "Continuity Generation"),
                ("constitutional_stability", "Constitutional Stability"),
            ],
        )

        _append_section(
            "Civilization Continuity Score",
            report.continuity_score,
            [
                ("scoring_id", "Scoring ID"),
                ("governance_continuity", "Governance Continuity"),
                ("institutional_continuity", "Institutional Continuity"),
                ("cultural_continuity", "Cultural Continuity"),
                ("overall_continuity", "Overall Continuity"),
            ],
        )

        lines.append("---")
        lines.append("")
        lines.append("## Immutable Continuity Ledger")
        lines.append("")
        if report.ledger_records:
            for idx, rec in enumerate(report.ledger_records, start=1):
                lines.append(f"### Entry {idx}")
                lines.append(f"- **Ledger ID:** `{rec.ledger_id}`")
                lines.append(f"- **Entry Type:** {rec.entry_type}")
                lines.append(f"- **Continuity Hash:** `{rec.continuity_hash}`")
                lines.append(f"- **Previous Hash:** `{rec.previous_hash}`")
                lines.append(f"- **Immutable Proof:** `{rec.immutable_proof}`")
                lines.append("")
        else:
            lines.append("*No ledger entries.*")
            lines.append("")

        with open(filepath, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        return filepath

    def export_html(self, report: ContinuumGovernanceReport) -> str:
        """Export a report to HTML and return the file path."""
        filename: str = f"continuum_governance_{report.report_id}.html"
        filepath: str = os.path.join(self._output_dir, filename)

        def _score_color(score: float) -> str:
            if score >= 0.9:
                return "#2e7d32"
            if score >= 0.75:
                return "#1565c0"
            if score >= 0.6:
                return "#f9a825"
            if score >= 0.4:
                return "#e65100"
            return "#c62828"

        def _section_card(title: str, schema_obj: Any, fields: list[tuple[str, str]]) -> str:
            if schema_obj is None:
                return f"<div class='card'><h3>{title}</h3><p class='no-data'>No data available.</p></div>"
            rows: list[str] = []
            for field_name, display_name in fields:
                value = getattr(schema_obj, field_name, None)
                if isinstance(value, list):
                    rendered: str = ", ".join(str(v) for v in value) if value else "<span class='empty'>none</span>"
                elif isinstance(value, float):
                    rendered = f"{value:.4f}"
                else:
                    rendered = str(value) if value else "<span class='empty'>none</span>"
                rows.append(f"<tr><td class='label'>{display_name}</td><td>{rendered}</td></tr>")
            return f"<div class='card'><h3>{title}</h3><table>{''.join(rows)}</table></div>"

        engine_score: float = report.overall_continuum_score
        color: str = _score_color(engine_score)

        sections: list[str] = []
        sections.append(
            _section_card(
                "Inter-Civilization Governance",
                report.inter_governance,
                [
                    ("governance_id", "Governance ID"),
                    ("connected_civilizations", "Connected Civilizations"),
                    ("governance_protocols", "Governance Protocols"),
                    ("cross_civilization_policies", "Cross-Civilization Policies"),
                    ("federation_strength", "Federation Strength"),
                ],
            )
        )
        sections.append(
            _section_card(
                "Autonomous Treaty Federation",
                report.treaty_federation,
                [
                    ("federation_id", "Federation ID"),
                    ("member_civilizations", "Member Civilizations"),
                    ("active_treaties", "Active Treaties"),
                    ("federation_cohesion", "Federation Cohesion"),
                    ("treaty_compliance_pct", "Treaty Compliance %"),
                ],
            )
        )
        sections.append(
            _section_card(
                "Sovereign Continuity Enforcement",
                report.continuity_enforcement,
                [
                    ("enforcement_id", "Enforcement ID"),
                    ("continuity_rules", "Continuity Rules"),
                    ("enforcement_actions", "Enforcement Actions"),
                    ("continuity_integrity", "Continuity Integrity"),
                    ("violation_count", "Violation Count"),
                ],
            )
        )
        sections.append(
            _section_card(
                "Governance Immortality Model",
                report.immortality_model,
                [
                    ("immortality_id", "Immortality ID"),
                    ("immortality_strategies", "Immortality Strategies"),
                    ("projected_survival_years", "Projected Survival (Years)"),
                    ("institutional_memory_depth", "Institutional Memory Depth"),
                    ("succession_readiness", "Succession Readiness"),
                ],
            )
        )
        sections.append(
            _section_card(
                "Constitutional Continuity",
                report.constitutional_continuity,
                [
                    ("continuity_id", "Continuity ID"),
                    ("amendment_chain", "Amendment Chain"),
                    ("constitutional_lineage_hash", "Lineage Hash"),
                    ("continuity_generation", "Continuity Generation"),
                    ("constitutional_stability", "Constitutional Stability"),
                ],
            )
        )
        sections.append(
            _section_card(
                "Civilization Continuity Score",
                report.continuity_score,
                [
                    ("scoring_id", "Scoring ID"),
                    ("governance_continuity", "Governance Continuity"),
                    ("institutional_continuity", "Institutional Continuity"),
                    ("cultural_continuity", "Cultural Continuity"),
                    ("overall_continuity", "Overall Continuity"),
                ],
            )
        )

        ledger_rows: list[str] = []
        if report.ledger_records:
            for rec in report.ledger_records:
                ledger_rows.append(
                    "<tr>"
                    f"<td class='hash'>{rec.ledger_id}</td>"
                    f"<td>{rec.entry_type}</td>"
                    f"<td class='hash'>{rec.continuity_hash[:16]}...</td>"
                    f"<td class='hash'>{rec.previous_hash[:16]}...</td>"
                    f"<td class='hash'>{rec.immutable_proof[:16]}...</td>"
                    "</tr>"
                )
        ledger_table: str = (
            "<table class='ledger-table'><thead><tr>"
            "<th>Ledger ID</th><th>Entry Type</th><th>Continuity Hash</th>"
            "<th>Previous Hash</th><th>Immutable Proof</th>"
            "</tr></thead><tbody>"
            + "".join(ledger_rows)
            + "</tbody></table>"
        )

        html: str = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Continuum Governance Report — {report.report_id}</title>
<style>
  body {{ font-family: 'Segoe UI', system-ui, sans-serif; margin: 0; padding: 2rem; background: #0a0e27; color: #e0e0e0; }}
  .container {{ max-width: 1200px; margin: 0 auto; }}
  h1 {{ color: #64b5f6; border-bottom: 2px solid #1a237e; padding-bottom: 0.5rem; }}
  h2 {{ color: #90caf9; margin-top: 2rem; }}
  .score-badge {{ display: inline-block; padding: 0.5rem 1.5rem; border-radius: 2rem; font-size: 1.5rem; font-weight: bold; color: #fff; background: {color}; }}
  .meta {{ display: flex; gap: 2rem; flex-wrap: wrap; margin: 1rem 0; }}
  .grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(360px, 1fr)); gap: 1rem; margin: 1.5rem 0; }}
  .card {{ background: #121a3a; border: 1px solid #1a237e; border-radius: 8px; padding: 1rem; }}
  .card h3 {{ margin-top: 0; color: #64b5f6; border-bottom: 1px solid #1a237e; padding-bottom: 0.5rem; }}
  table {{ width: 100%; border-collapse: collapse; }}
  td {{ padding: 0.4rem 0.5rem; border-bottom: 1px solid #1a237e; }}
  .label {{ font-weight: 600; color: #90caf9; white-space: nowrap; width: 1%; }}
  .empty {{ color: #666; font-style: italic; }}
  .no-data {{ color: #666; font-style: italic; }}
  .hash {{ font-family: 'Consolas', 'Courier New', monospace; font-size: 0.85em; }}
  .ledger-table {{ margin-top: 0.5rem; }}
  .ledger-table th {{ background: #1a237e; color: #90caf9; padding: 0.5rem; text-align: left; }}
  .summary-box {{ background: #121a3a; border: 1px solid #1a237e; border-radius: 8px; padding: 1rem 1.5rem; margin: 1rem 0; font-size: 1.05em; line-height: 1.6; }}
  footer {{ margin-top: 3rem; padding-top: 1rem; border-top: 1px solid #1a237e; color: #666; font-size: 0.85em; }}
</style>
</head>
<body>
<div class="container">
  <h1>Autonomous Interstellar Sovereign Intelligence Continuum</h1>
  <h2>Governance Report</h2>
  <div class="meta">
    <div><strong>Report ID:</strong> <span class="hash">{report.report_id}</span></div>
    <div><strong>Generated:</strong> {report.generated_at.isoformat()}</div>
  </div>
  <div style="margin: 1rem 0;">
    <span class="score-badge">{engine_score:.4f}</span>
  </div>
  <h2>Summary</h2>
  <div class="summary-box">{report.summary}</div>
  <h2>Governance Components</h2>
  <div class="grid">
    {''.join(sections)}
  </div>
  <h2>Immutable Continuity Ledger</h2>
  {ledger_table if report.ledger_records else '<p class="no-data">No ledger entries.</p>'}
  <footer>
    Continum Governance Engine v1.0.0 — Autonomous Interstellar Sovereign Intelligence Continuum
    &mdash; Generated {datetime.utcnow().isoformat()}
  </footer>
</div>
</body>
</html>"""

        with open(filepath, "w", encoding="utf-8") as fh:
            fh.write(html)
        return filepath
