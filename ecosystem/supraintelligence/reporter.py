from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any

from ecosystem.supraintelligence.engine import (
    SupraIntelligenceEcosystemEngine,
)


class SupraIntelligenceEcosystemReporter:
    """Generates reports from ecosystem assessment data in JSON, Markdown, and HTML."""

    def __init__(self) -> None:
        self._engine = SupraIntelligenceEcosystemEngine.get_instance()

    def export_json(
        self,
        data: dict[str, Any] | None = None,
        output_dir: str | None = None,
    ) -> str:
        report = self._engine.assess(data)
        report_dict = json.loads(report.model_dump_json())
        json_str = json.dumps(report_dict, indent=2, default=str, ensure_ascii=False)

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            filename = f"supra_intelligence_report_{report.report_id}.json"
            filepath = os.path.join(output_dir, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(json_str)
            return filepath

        return json_str

    def export_markdown(
        self,
        data: dict[str, Any] | None = None,
        output_dir: str | None = None,
    ) -> str:
        report = self._engine.assess(data)

        lines: list[str] = [
            "# SupraIntelligence Ecosystem Report",
            f"**Report ID:** `{report.report_id}`",
            f"**Generated:** {report.generated_at.isoformat()}",
            f"**Overall Ecosystem Score:** {report.overall_ecosystem_score:.2f}%",
            "",
            "---",
            "",
        ]

        lines.append("## Summary")
        lines.append(report.summary)
        lines.append("")

        if report.orchestration:
            o = report.orchestration
            lines.extend([
                "## 1. SupraIntelligence Orchestration",
                f"- **ID:** `{o.orchestration_id}`",
                f"- **Connected Ecosystems:** {len(o.connected_ecosystems)}",
                f"- **Orchestration Layers:** {o.orchestration_layers}",
                f"- **Intelligence Flow Rate:** {o.intelligence_flow_rate:.4f}",
                f"- **Orchestration Health:** {o.orchestration_health:.2f}%",
                "",
            ])

        if report.equilibrium:
            e = report.equilibrium
            lines.extend([
                "## 2. Collective Cognition Equilibrium",
                f"- **ID:** `{e.equilibrium_id}`",
                f"- **Participating Intelligences:** {e.participating_intelligences}",
                f"- **Cognition Load Distribution:** {e.cognition_load_distribution:.4f}",
                f"- **Equilibrium Stability:** {e.equilibrium_stability:.2f}%",
                f"- **Cognitive Conflict Count:** {e.cognitive_conflict_count}",
                "",
            ])

        if report.metabolism:
            m = report.metabolism
            lines.extend([
                "## 3. Distributed Intelligence Metabolism",
                f"- **ID:** `{m.metabolism_id}`",
                f"- **Intelligence Throughput:** {m.intelligence_throughput:.4f}",
                f"- **Energy Efficiency:** {m.energy_efficiency:.2f}%",
                f"- **Waste Heat Ratio:** {m.waste_heat_ratio:.4f}",
                f"- **Metabolic Health:** {m.metabolic_health:.2f}%",
                "",
            ])

        if report.balancing:
            b = report.balancing
            lines.extend([
                "## 4. Ecosystem Adaptive Balancing",
                f"- **ID:** `{b.balancing_id}`",
                f"- **Adaptation Triggers:** {len(b.adaptation_triggers)}",
                f"- **Balancing Actions:** {b.balancing_actions}",
                f"- **Adaptation Success Rate:** {b.adaptation_success_rate:.2f}%",
                f"- **Homeostasis Index:** {b.homeostasis_index:.2f}%",
                "",
            ])

        if report.resilience:
            r = report.resilience
            lines.extend([
                "## 5. Intelligence Resilience Propagation",
                f"- **ID:** `{r.resilience_id}`",
                f"- **Source Ecosystem:** {r.source_ecosystem}",
                f"- **Propagation Targets:** {len(r.propagation_targets)}",
                f"- **Resilience Transfer %:** {r.resilience_transfer_pct:.2f}%",
                f"- **Propagation Success:** {'Yes' if r.propagation_success else 'No'}",
                "",
            ])

        if report.coordination:
            c = report.coordination
            lines.extend([
                "## 6. Civilization Coordination Stability",
                f"- **ID:** `{c.coordination_id}`",
                f"- **Coordinated Civilizations:** {c.coordinated_civilizations}",
                f"- **Sync Accuracy:** {c.sync_accuracy_pct:.2f}%",
                f"- **Coordination Latency:** {c.coordination_latency_ms:.4f} ms",
                f"- **Stability Margin:** {c.stability_margin:.2f}%",
                "",
            ])

        if report.entropy_governance:
            g = report.entropy_governance
            lines.extend([
                "## 7. Entropy Resistant Governance",
                f"- **ID:** `{g.governance_id}`",
                f"- **Entropy Sources:** {len(g.entropy_sources)}",
                f"- **Resistance Strategies:** {len(g.resistance_strategies)}",
                f"- **Entropy Level:** {g.entropy_level:.4f}",
                f"- **Governance Robustness:** {g.governance_robustness:.2f}%",
                "",
            ])

        md_content = "\n".join(lines)

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            filename = f"supra_intelligence_report_{report.report_id}.md"
            filepath = os.path.join(output_dir, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(md_content)
            return filepath

        return md_content

    def export_html(
        self,
        data: dict[str, Any] | None = None,
        output_dir: str | None = None,
    ) -> str:
        report = self._engine.assess(data)

        html_parts: list[str] = [
            "<!DOCTYPE html>",
            "<html lang='en'>",
            "<head>",
            "<meta charset='UTF-8'>",
            "<meta name='viewport' content='width=device-width, initial-scale=1.0'>",
            "<title>SupraIntelligence Ecosystem Report</title>",
            "<style>",
            "body { font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; "
            "margin: 40px; background: #0a0a0f; color: #e0e0e0; }",
            "h1 { color: #00e5ff; border-bottom: 2px solid #00e5ff; padding-bottom: 10px; }",
            "h2 { color: #76ff03; margin-top: 30px; }",
            ".score { font-size: 2em; color: #ffd740; }",
            ".card { background: #1a1a2e; border: 1px solid #333; border-radius: 8px; "
            "padding: 20px; margin: 15px 0; }",
            ".label { color: #9e9e9e; }",
            ".value { color: #e0e0e0; font-weight: bold; }",
            "ul { list-style: none; padding: 0; }",
            "li { padding: 5px 0; }",
            "</style>",
            "</head>",
            "<body>",
            f"<h1>SupraIntelligence Ecosystem Report</h1>",
            f"<div class='card'>",
            f"<p><span class='label'>Report ID:</span> <span class='value'>{report.report_id}</span></p>",
            f"<p><span class='label'>Generated:</span> {report.generated_at.isoformat()}</p>",
            f"<p class='score'>Overall Score: {report.overall_ecosystem_score:.2f}%</p>",
            f"</div>",
            f"<div class='card'><h2>Summary</h2><p>{report.summary}</p></div>",
        ]

        sections = [
            ("SupraIntelligence Orchestration", report.orchestration),
            ("Collective Cognition Equilibrium", report.equilibrium),
            ("Distributed Intelligence Metabolism", report.metabolism),
            ("Ecosystem Adaptive Balancing", report.balancing),
            ("Intelligence Resilience Propagation", report.resilience),
            ("Civilization Coordination Stability", report.coordination),
            ("Entropy Resistant Governance", report.entropy_governance),
        ]

        for title, obj in sections:
            if obj is None:
                continue
            html_parts.append(f"<div class='card'><h2>{title}</h2><ul>")
            for field_name in obj.model_fields:
                value = getattr(obj, field_name)
                html_parts.append(
                    f"<li><span class='label'>{field_name}:</span> "
                    f"<span class='value'>{value}</span></li>"
                )
            html_parts.append("</ul></div>")

        html_parts.append("</body></html>")
        html_content = "\n".join(html_parts)

        if output_dir:
            os.makedirs(output_dir, exist_ok=True)
            filename = f"supra_intelligence_report_{report.report_id}.html"
            filepath = os.path.join(output_dir, filename)
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(html_content)
            return filepath

        return html_content
