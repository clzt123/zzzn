"""HumanCivilizationSymbiosisReporter — exports symbiosis reports in multiple formats."""
from __future__ import annotations

import json
import os
from typing import Optional

from civilization.human_symbiosis.schemas import HumanCivilizationSymbiosisReport


class HumanCivilizationSymbiosisReporter:
    """Exports human civilization symbiosis reports to JSON, Markdown, HTML, and Grafana formats."""

    output_dir: str = "operations/reports/output"

    def __init__(self, output_dir: str = "operations/reports/output"):
        self.output_dir = output_dir

    def _ensure_output_dir(self) -> None:
        """Create the output directory if it does not exist."""
        os.makedirs(self.output_dir, exist_ok=True)

    def export_json(self, report: HumanCivilizationSymbiosisReport, filename: str = "symbiosis_report.json") -> str:
        """Export the report as a JSON file.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report.model_dump(mode="json"), f, indent=2)
        return os.path.abspath(filepath)

    def export_markdown(self, report: HumanCivilizationSymbiosisReport, filename: str = "symbiosis_report.md") -> str:
        """Export the report as a Markdown file.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)

        lines = [
            "# Human Civilization Symbiosis Report",
            "",
            f"**Report ID:** {report.report_id}",
            f"**Generated At:** {report.generated_at.isoformat()}",
            f"**Overall Symbiosis Score:** {report.overall_symbiosis_score:.4f}",
            "",
            "---",
            "",
        ]

        if report.collaboration:
            col = report.collaboration
            lines.extend([
                "## Large-Scale Human-AI Collaboration",
                "",
                f"- **Domain:** {col.collaboration_domain}",
                f"- **Human Population:** {col.human_population_estimate}",
                f"- **AI Agents:** {col.ai_agents_count}",
                f"- **Modality:** {col.collaboration_modality}",
                f"- **Synergy Score:** {col.synergy_score:.4f}",
                f"- **Agency Preservation:** {col.human_agency_preservation:.4f}",
                f"- **Outcomes:** {', '.join(col.collaboration_outcomes) if col.collaboration_outcomes else 'none'}",
                f"- **Hash:** {col.collaboration_hash[:16]}...",
                "",
            ])

        if report.global_trust:
            gt = report.global_trust
            lines.extend([
                "## Global Operational Trust Model",
                "",
                f"- **Domain:** {gt.trust_domain}",
                f"- **Population Segment:** {gt.population_segment}",
                f"- **Trust Index:** {gt.trust_index:.4f}",
                f"- **Trust Velocity:** {gt.trust_velocity:.4f}",
                f"- **Trust Volatility:** {gt.trust_volatility:.4f}",
                f"- **Erosion Events:** {gt.erosion_events_detected}",
                f"- **Restoration Capacity:** {gt.trust_restoration_capacity:.4f}",
                f"- **Hash:** {gt.trust_hash[:16]}...",
                "",
            ])

        if report.decision_health:
            dh = report.decision_health
            lines.extend([
                "## Cognitive Load & Decision Health",
                "",
                f"- **Decision Maker Role:** {dh.decision_maker_role}",
                f"- **Cognitive Load Index:** {dh.cognitive_load_index:.4f}",
                f"- **Decision Quality Score:** {dh.decision_quality_score:.4f}",
                f"- **Fatigue Indicators:** {', '.join(dh.fatigue_indicators) if dh.fatigue_indicators else 'none'}",
                f"- **Intervention Recommended:** {dh.intervention_recommended}",
                f"- **Decision Latency (ms):** {dh.decision_latency_ms}",
                f"- **Error Rate:** {dh.error_rate:.4f}",
                f"- **Hash:** {dh.health_hash[:16]}...",
                "",
            ])

        if report.societal_impact:
            si = report.societal_impact
            lines.extend([
                "## AI Societal Impact Governance",
                "",
                f"- **Impact Domain:** {si.impact_domain}",
                f"- **Affected Segments:** {', '.join(si.affected_population_segments) if si.affected_population_segments else 'none'}",
                f"- **Positive Impact Score:** {si.positive_impact_score:.4f}",
                f"- **Negative Impact Score:** {si.negative_impact_score:.4f}",
                f"- **Mitigation Strategies:** {', '.join(si.mitigation_strategies) if si.mitigation_strategies else 'none'}",
                f"- **Stakeholder Consensus:** {si.stakeholder_consensus_level:.4f}",
                f"- **Regulatory Compliance:** {si.regulatory_compliance_score:.4f}",
                f"- **Hash:** {si.governance_hash[:16]}...",
                "",
            ])

        if report.human_sovereignty:
            hs = report.human_sovereignty
            lines.extend([
                "## Human Sovereignty Reinforcement",
                "",
                f"- **Domain:** {hs.sovereignty_domain}",
                f"- **Override Mechanisms:** {', '.join(hs.human_override_mechanisms) if hs.human_override_mechanisms else 'none'}",
                f"- **Override Success Rate:** {hs.override_success_rate:.4f}",
                f"- **AI Decision Reversal Count:** {hs.ai_decision_reversal_count}",
                f"- **Human Decision Primacy Index:** {hs.human_decision_primacy_index:.4f}",
                f"- **Sovereign Gate Count:** {hs.sovereign_gate_count}",
                f"- **Reinforcement Effectiveness:** {hs.reinforcement_effectiveness:.4f}",
                f"- **Hash:** {hs.sovereignty_hash[:16]}...",
                "",
            ])

        if report.civilization_learning:
            cl = report.civilization_learning
            lines.extend([
                "## Civilization-Scale Co-Learning",
                "",
                f"- **Learning Domain:** {cl.learning_domain}",
                f"- **Participating Population:** {cl.participating_population}",
                f"- **Knowledge Retention Rate:** {cl.knowledge_retention_rate:.4f}",
                f"- **Skill Transfer Effectiveness:** {cl.skill_transfer_effectiveness:.4f}",
                f"- **Cross-Generational Transfer:** {cl.cross_generational_transfer:.4f}",
                f"- **Collective Intelligence Gain:** {cl.collective_intelligence_gain:.4f}",
                f"- **Learning Artifacts Count:** {cl.learning_artifacts_count}",
                f"- **Hash:** {cl.learning_hash[:16]}...",
                "",
            ])

        if report.cross_cultural_trust:
            ct = report.cross_cultural_trust
            lines.extend([
                "## Cross-Cultural Trust Dynamics",
                "",
                f"- **Culture A:** {ct.culture_a}",
                f"- **Culture B:** {ct.culture_b}",
                f"- **Trust Baseline:** {ct.trust_baseline:.4f}",
                f"- **Trust Trajectory:** {ct.trust_trajectory}",
                f"- **Cultural Compatibility:** {ct.cultural_compatibility_index:.4f}",
                f"- **Conflict Resolution Effectiveness:** {ct.conflict_resolution_effectiveness:.4f}",
                f"- **Cooperation Frequency:** {ct.cooperation_frequency:.4f}",
                f"- **Hash:** {ct.dynamics_hash[:16]}...",
                "",
            ])

        lines.append("---")
        lines.append(f"*Summary: {report.summary}*")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return os.path.abspath(filepath)

    def export_html(self, report: HumanCivilizationSymbiosisReport, filename: str = "symbiosis_report.html") -> str:
        """Export the report as an HTML file.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)

        col_rows = ""
        if report.collaboration:
            col = report.collaboration
            col_rows = f"""
            <tr><td>Domain</td><td>{col.collaboration_domain}</td></tr>
            <tr><td>Human Population</td><td>{col.human_population_estimate}</td></tr>
            <tr><td>AI Agents</td><td>{col.ai_agents_count}</td></tr>
            <tr><td>Modality</td><td>{col.collaboration_modality}</td></tr>
            <tr><td>Synergy Score</td><td>{(col.synergy_score if col else 0.0):.4f}</td></tr>
            <tr><td>Agency Preservation</td><td>{(col.human_agency_preservation if col else 0.0):.4f}</td></tr>
            """

        gt_rows = ""
        if report.global_trust:
            gt = report.global_trust
            gt_rows = f"""
            <tr><td>Domain</td><td>{gt.trust_domain}</td></tr>
            <tr><td>Population Segment</td><td>{gt.population_segment}</td></tr>
            <tr><td>Trust Index</td><td>{(gt.trust_index if gt else 0.0):.4f}</td></tr>
            <tr><td>Trust Velocity</td><td>{(gt.trust_velocity if gt else 0.0):.4f}</td></tr>
            <tr><td>Trust Volatility</td><td>{(gt.trust_volatility if gt else 0.0):.4f}</td></tr>
            <tr><td>Erosion Events</td><td>{gt.erosion_events_detected}</td></tr>
            <tr><td>Restoration Capacity</td><td>{(gt.trust_restoration_capacity if gt else 0.0):.4f}</td></tr>
            """

        dh_rows = ""
        if report.decision_health:
            dh = report.decision_health
            dh_rows = f"""
            <tr><td>Role</td><td>{dh.decision_maker_role}</td></tr>
            <tr><td>Cognitive Load Index</td><td>{(dh.cognitive_load_index if dh else 0.0):.4f}</td></tr>
            <tr><td>Decision Quality Score</td><td>{(dh.decision_quality_score if dh else 0.0):.4f}</td></tr>
            <tr><td>Intervention Recommended</td><td>{dh.intervention_recommended}</td></tr>
            <tr><td>Decision Latency (ms)</td><td>{dh.decision_latency_ms}</td></tr>
            <tr><td>Error Rate</td><td>{(dh.error_rate if dh else 0.0):.4f}</td></tr>
            """

        si_rows = ""
        if report.societal_impact:
            si = report.societal_impact
            si_rows = f"""
            <tr><td>Impact Domain</td><td>{si.impact_domain}</td></tr>
            <tr><td>Positive Impact Score</td><td>{(si.positive_impact_score if si else 0.0):.4f}</td></tr>
            <tr><td>Negative Impact Score</td><td>{(si.negative_impact_score if si else 0.0):.4f}</td></tr>
            <tr><td>Stakeholder Consensus</td><td>{(si.stakeholder_consensus_level if si else 0.0):.4f}</td></tr>
            <tr><td>Regulatory Compliance</td><td>{(si.regulatory_compliance_score if si else 0.0):.4f}</td></tr>
            """

        hs_rows = ""
        if report.human_sovereignty:
            hs = report.human_sovereignty
            hs_rows = f"""
            <tr><td>Domain</td><td>{hs.sovereignty_domain}</td></tr>
            <tr><td>Override Success Rate</td><td>{(hs.override_success_rate if hs else 0.0):.4f}</td></tr>
            <tr><td>AI Decision Reversal Count</td><td>{hs.ai_decision_reversal_count}</td></tr>
            <tr><td>Human Decision Primacy</td><td>{(hs.human_decision_primacy_index if hs else 0.0):.4f}</td></tr>
            <tr><td>Sovereign Gate Count</td><td>{hs.sovereign_gate_count}</td></tr>
            <tr><td>Reinforcement Effectiveness</td><td>{(hs.reinforcement_effectiveness if hs else 0.0):.4f}</td></tr>
            """

        cl_rows = ""
        if report.civilization_learning:
            cl = report.civilization_learning
            cl_rows = f"""
            <tr><td>Learning Domain</td><td>{cl.learning_domain}</td></tr>
            <tr><td>Participating Population</td><td>{cl.participating_population}</td></tr>
            <tr><td>Knowledge Retention</td><td>{(cl.knowledge_retention_rate if cl else 0.0):.4f}</td></tr>
            <tr><td>Skill Transfer Effectiveness</td><td>{(cl.skill_transfer_effectiveness if cl else 0.0):.4f}</td></tr>
            <tr><td>Cross-Generational Transfer</td><td>{(cl.cross_generational_transfer if cl else 0.0):.4f}</td></tr>
            <tr><td>Collective Intelligence Gain</td><td>{(cl.collective_intelligence_gain if cl else 0.0):.4f}</td></tr>
            <tr><td>Learning Artifacts</td><td>{cl.learning_artifacts_count}</td></tr>
            """

        ct_rows = ""
        if report.cross_cultural_trust:
            ct = report.cross_cultural_trust
            ct_rows = f"""
            <tr><td>Culture A</td><td>{ct.culture_a}</td></tr>
            <tr><td>Culture B</td><td>{ct.culture_b}</td></tr>
            <tr><td>Trust Baseline</td><td>{(ct.trust_baseline if ct else 0.0):.4f}</td></tr>
            <tr><td>Trust Trajectory</td><td>{ct.trust_trajectory}</td></tr>
            <tr><td>Cultural Compatibility</td><td>{(ct.cultural_compatibility_index if ct else 0.0):.4f}</td></tr>
            <tr><td>Conflict Resolution</td><td>{(ct.conflict_resolution_effectiveness if ct else 0.0):.4f}</td></tr>
            <tr><td>Cooperation Frequency</td><td>{(ct.cooperation_frequency if ct else 0.0):.4f}</td></tr>
            """

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Human Civilization Symbiosis Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 2em; }}
        h1 {{ color: #2c3e50; }}
        h2 {{ color: #34495e; }}
        .score {{ font-size: 2em; color: #27ae60; }}
        table {{ border-collapse: collapse; width: 100%; margin-bottom: 1em; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #2c3e50; color: white; }}
    </style>
</head>
<body>
    <h1>Human Civilization Symbiosis Report</h1>
    <p><strong>Report ID:</strong> {report.report_id}</p>
    <p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>
    <p><strong>Overall Symbiosis Score:</strong> <span class="score">{report.overall_symbiosis_score:.4f}</span></p>
    <hr>

    <h2>Large-Scale Human-AI Collaboration</h2>
    <table>{col_rows}</table>

    <h2>Global Operational Trust Model</h2>
    <table>{gt_rows}</table>

    <h2>Cognitive Load & Decision Health</h2>
    <table>{dh_rows}</table>

    <h2>AI Societal Impact Governance</h2>
    <table>{si_rows}</table>

    <h2>Human Sovereignty Reinforcement</h2>
    <table>{hs_rows}</table>

    <h2>Civilization-Scale Co-Learning</h2>
    <table>{cl_rows}</table>

    <h2>Cross-Cultural Trust Dynamics</h2>
    <table>{ct_rows}</table>

    <hr>
    <p><em>Summary: {report.summary}</em></p>
</body>
</html>"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
        return os.path.abspath(filepath)

    def export_grafana(self, report: HumanCivilizationSymbiosisReport, filename: str = "symbiosis_grafana.json") -> str:
        """Export the report as a Grafana dashboard JSON definition.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)

        panels = [
            {
                "title": "Overall Symbiosis Score",
                "type": "gauge",
                "value": report.overall_symbiosis_score,
                "max": 100,
            }
        ]

        if report.collaboration:
            panels.append({
                "title": "Collaboration Synergy Score",
                "type": "gauge",
                "value": report.collaboration.synergy_score,
                "max": 100,
            })
            panels.append({
                "title": "Human Agency Preservation",
                "type": "gauge",
                "value": report.collaboration.human_agency_preservation,
                "max": 100,
            })

        if report.global_trust:
            panels.append({
                "title": "Global Trust Index",
                "type": "gauge",
                "value": report.global_trust.trust_index,
                "max": 100,
            })

        if report.decision_health:
            panels.append({
                "title": "Decision Quality Score",
                "type": "gauge",
                "value": report.decision_health.decision_quality_score,
                "max": 100,
            })

        if report.societal_impact:
            panels.append({
                "title": "Positive Societal Impact",
                "type": "gauge",
                "value": report.societal_impact.positive_impact_score,
                "max": 100,
            })

        if report.human_sovereignty:
            panels.append({
                "title": "Human Decision Primacy",
                "type": "gauge",
                "value": report.human_sovereignty.human_decision_primacy_index,
                "max": 100,
            })

        if report.civilization_learning:
            panels.append({
                "title": "Collective Intelligence Gain",
                "type": "gauge",
                "value": report.civilization_learning.collective_intelligence_gain,
                "max": 100,
            })

        if report.cross_cultural_trust:
            panels.append({
                "title": "Cross-Cultural Trust Baseline",
                "type": "gauge",
                "value": report.cross_cultural_trust.trust_baseline,
                "max": 100,
            })

        dashboard = {
            "dashboard": {
                "title": f"Human Civilization Symbiosis — {report.report_id}",
                "panels": panels,
            }
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(dashboard, f, indent=2)
        return os.path.abspath(filepath)
