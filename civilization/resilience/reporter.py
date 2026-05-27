"""CivilizationResilienceReporter — exports resilience reports in multiple formats."""
from __future__ import annotations

import json
import os
from typing import Optional

from civilization.resilience.schemas import CivilizationResilienceReport


class CivilizationResilienceReporter:
    """Exports resilience reports to JSON, Markdown, HTML, and Grafana dashboard JSON formats."""

    output_dir: str = "operations/reports/output"

    def __init__(self, output_dir: Optional[str] = None):
        if output_dir is not None:
            self.output_dir = output_dir

    def _ensure_output_dir(self):
        """Create the output directory if it does not exist."""
        os.makedirs(self.output_dir, exist_ok=True)

    def export_json(self, report: CivilizationResilienceReport, filename: str = "resilience_report.json") -> str:
        """Export the report as a JSON file.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(report.model_dump(mode="json"), f, indent=2)
        return os.path.abspath(filepath)

    def export_markdown(self, report: CivilizationResilienceReport, filename: str = "resilience_report.md") -> str:
        """Export the report as a Markdown file.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)

        lines = [
            "# Civilization Resilience Report",
            "",
            f"**Report ID:** {report.report_id}",
            f"**Generated At:** {report.generated_at.isoformat()}",
            f"**Overall Resilience Score:** {(report.overall_resilience_score):.4f}",
            "",
            "---",
            "",
        ]

        if report.long_cycle:
            lc = report.long_cycle
            lines.extend([
                "## Long Cycle System Resilience",
                "",
                f"- **System:** {lc.system_identifier}",
                f"- **Observation Period:** {lc.observation_period_years} years",
                f"- **Adaptive Capacity:** {lc.adaptive_capacity:.4f}",
                f"- **Absorptive Capacity:** {lc.absorptive_capacity:.4f}",
                f"- **Restorative Capacity:** {lc.restorative_capacity:.4f}",
                f"- **Resilience Index:** {lc.long_cycle_resilience_index:.4f}",
                f"- **Hash:** {lc.resilience_hash}",
                "",
            ])

        if report.black_swan:
            bs = report.black_swan
            lines.extend([
                "## Black Swan Propagation Forecast",
                "",
                f"- **Event Type:** {bs.event_type}",
                f"- **Origin Region:** {bs.origin_region}",
                f"- **Estimated Probability:** {bs.estimated_probability:.4f}",
                f"- **Impact Magnitude:** {bs.impact_magnitude:.4f}",
                f"- **Cascade Depth:** {bs.cascade_depth}",
                f"- **Detection Lead Time:** {bs.detection_lead_time_days} days",
                f"- **Hash:** {bs.forecast_hash}",
                "",
            ])

        if report.cascading_failure:
            cf = report.cascading_failure
            lines.extend([
                "## Global Cascading Failure Model",
                "",
                f"- **Trigger Node:** {cf.trigger_node}",
                f"- **Propagation Speed:** {cf.failure_propagation_speed:.4f}",
                f"- **Containment Effectiveness:** {cf.containment_effectiveness:.4f}",
                f"- **Systemic Risk Score:** {cf.systemic_risk_score:.4f}",
                f"- **Recovery Estimate:** {cf.recovery_time_estimate_days} days",
                f"- **Hash:** {cf.model_hash}",
                "",
            ])

        if report.stability_index:
            si = report.stability_index
            lines.extend([
                "## Civilizational Stability Index",
                "",
                f"- **Civilization:** {si.civilization_identifier}",
                f"- **Political Stability:** {si.political_stability:.4f}",
                f"- **Economic Stability:** {si.economic_stability:.4f}",
                f"- **Social Cohesion:** {si.social_cohesion:.4f}",
                f"- **Institutional Resilience:** {si.institutional_resilience:.4f}",
                f"- **Environmental Stress:** {si.environmental_stress:.4f}",
                f"- **Composite Stability:** {si.composite_stability_index:.4f}",
                f"- **Hash:** {si.stability_hash}",
                "",
            ])

        if report.trans_generational:
            tg = report.trans_generational
            lines.extend([
                "## Trans-Generational Governance Continuity",
                "",
                f"- **Generation Count:** {tg.generation_count}",
                f"- **Continuity Score:** {tg.continuity_score:.4f}",
                f"- **Policy Preservation Rate:** {tg.policy_preservation_rate:.4f}",
                f"- **Institutional Memory Depth:** {tg.institutional_memory_depth_years} years",
                f"- **Succession Stability:** {tg.succession_stability:.4f}",
                f"- **Constitutional Amendments Preserved:** {tg.constitutional_amendments_preserved}",
                f"- **Hash:** {tg.continuity_hash}",
                "",
            ])

        if report.infrastructure_stress:
            inf = report.infrastructure_stress
            lines.extend([
                "## Critical Infrastructure Stress Test",
                "",
                f"- **Infrastructure Type:** {inf.infrastructure_type}",
                f"- **Stress Scenario:** {inf.stress_scenario}",
                f"- **Failure Threshold:** {inf.failure_threshold:.4f}",
                f"- **Current Stress Level:** {inf.current_stress_level:.4f}",
                f"- **Redundancy Available:** {inf.redundancy_available}",
                f"- **Time to Failure:** {inf.time_to_failure_hours} hours",
                f"- **Cascading Impact:** {inf.cascading_impact_score:.4f}",
                f"- **Hash:** {inf.stress_test_hash}",
                "",
            ])

        if report.early_warning:
            ew = report.early_warning
            lines.extend([
                "## Societal Collapse Early Warning",
                "",
                f"- **Warning Level:** {ew.warning_level}",
                f"- **Composite Risk Score:** {ew.composite_risk_score:.4f}",
                f"- **False Positive Rate:** {ew.false_positive_rate:.4f}",
                f"- **Time to Critical Horizon:** {ew.time_to_critical_horizon_months} months",
                f"- **Hash:** {ew.warning_hash}",
                "",
            ])

        lines.append("---")
        lines.append(f"*Summary: {report.summary}*")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return os.path.abspath(filepath)

    def export_html(self, report: CivilizationResilienceReport, filename: str = "resilience_report.html") -> str:
        """Export the report as an HTML file.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)

        lc_html = ""
        if report.long_cycle:
            lc = report.long_cycle
            lc_html = f"""
            <h2>Long Cycle System Resilience</h2>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>System</td><td>{lc.system_identifier}</td></tr>
                <tr><td>Observation Period (years)</td><td>{lc.observation_period_years}</td></tr>
                <tr><td>Adaptive Capacity</td><td>{(lc.adaptive_capacity if lc else 0.0):.4f}</td></tr>
                <tr><td>Absorptive Capacity</td><td>{(lc.absorptive_capacity if lc else 0.0):.4f}</td></tr>
                <tr><td>Restorative Capacity</td><td>{(lc.restorative_capacity if lc else 0.0):.4f}</td></tr>
                <tr><td>Resilience Index</td><td>{(lc.long_cycle_resilience_index if lc else 0.0):.4f}</td></tr>
                <tr><td>Hash</td><td>{lc.resilience_hash}</td></tr>
            </table>"""

        bs_html = ""
        if report.black_swan:
            bs = report.black_swan
            bs_html = f"""
            <h2>Black Swan Propagation Forecast</h2>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>Event Type</td><td>{bs.event_type}</td></tr>
                <tr><td>Origin Region</td><td>{bs.origin_region}</td></tr>
                <tr><td>Estimated Probability</td><td>{(bs.estimated_probability if bs else 0.0):.4f}</td></tr>
                <tr><td>Impact Magnitude</td><td>{(bs.impact_magnitude if bs else 0.0):.4f}</td></tr>
                <tr><td>Cascade Depth</td><td>{bs.cascade_depth}</td></tr>
                <tr><td>Detection Lead Time (days)</td><td>{bs.detection_lead_time_days}</td></tr>
                <tr><td>Hash</td><td>{bs.forecast_hash}</td></tr>
            </table>"""

        cf_html = ""
        if report.cascading_failure:
            cf = report.cascading_failure
            cf_html = f"""
            <h2>Global Cascading Failure Model</h2>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>Trigger Node</td><td>{cf.trigger_node}</td></tr>
                <tr><td>Propagation Speed</td><td>{(cf.failure_propagation_speed if cf else 0.0):.4f}</td></tr>
                <tr><td>Containment Effectiveness</td><td>{(cf.containment_effectiveness if cf else 0.0):.4f}</td></tr>
                <tr><td>Systemic Risk Score</td><td>{(cf.systemic_risk_score if cf else 0.0):.4f}</td></tr>
                <tr><td>Recovery Estimate (days)</td><td>{cf.recovery_time_estimate_days}</td></tr>
                <tr><td>Hash</td><td>{cf.model_hash}</td></tr>
            </table>"""

        si_html = ""
        if report.stability_index:
            si = report.stability_index
            si_html = f"""
            <h2>Civilizational Stability Index</h2>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>Civilization</td><td>{si.civilization_identifier}</td></tr>
                <tr><td>Political Stability</td><td>{(si.political_stability if si else 0.0):.4f}</td></tr>
                <tr><td>Economic Stability</td><td>{(si.economic_stability if si else 0.0):.4f}</td></tr>
                <tr><td>Social Cohesion</td><td>{(si.social_cohesion if si else 0.0):.4f}</td></tr>
                <tr><td>Institutional Resilience</td><td>{(si.institutional_resilience if si else 0.0):.4f}</td></tr>
                <tr><td>Environmental Stress</td><td>{(si.environmental_stress if si else 0.0):.4f}</td></tr>
                <tr><td>Composite Stability</td><td>{(si.composite_stability_index if si else 0.0):.4f}</td></tr>
                <tr><td>Hash</td><td>{si.stability_hash}</td></tr>
            </table>"""

        tg_html = ""
        if report.trans_generational:
            tg = report.trans_generational
            tg_html = f"""
            <h2>Trans-Generational Governance Continuity</h2>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>Generation Count</td><td>{tg.generation_count}</td></tr>
                <tr><td>Continuity Score</td><td>{(tg.continuity_score if tg else 0.0):.4f}</td></tr>
                <tr><td>Policy Preservation Rate</td><td>{(tg.policy_preservation_rate if tg else 0.0):.4f}</td></tr>
                <tr><td>Institutional Memory Depth (years)</td><td>{tg.institutional_memory_depth_years}</td></tr>
                <tr><td>Succession Stability</td><td>{(tg.succession_stability if tg else 0.0):.4f}</td></tr>
                <tr><td>Constitutional Amendments Preserved</td><td>{tg.constitutional_amendments_preserved}</td></tr>
                <tr><td>Hash</td><td>{tg.continuity_hash}</td></tr>
            </table>"""

        inf_html = ""
        if report.infrastructure_stress:
            inf = report.infrastructure_stress
            inf_html = f"""
            <h2>Critical Infrastructure Stress Test</h2>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>Infrastructure Type</td><td>{inf.infrastructure_type}</td></tr>
                <tr><td>Stress Scenario</td><td>{inf.stress_scenario}</td></tr>
                <tr><td>Failure Threshold</td><td>{(inf.failure_threshold if inf else 0.0):.4f}</td></tr>
                <tr><td>Current Stress Level</td><td>{(inf.current_stress_level if inf else 0.0):.4f}</td></tr>
                <tr><td>Redundancy Available</td><td>{inf.redundancy_available}</td></tr>
                <tr><td>Time to Failure (hours)</td><td>{inf.time_to_failure_hours}</td></tr>
                <tr><td>Cascading Impact</td><td>{(inf.cascading_impact_score if inf else 0.0):.4f}</td></tr>
                <tr><td>Hash</td><td>{inf.stress_test_hash}</td></tr>
            </table>"""

        ew_html = ""
        if report.early_warning:
            ew = report.early_warning
            ew_html = f"""
            <h2>Societal Collapse Early Warning</h2>
            <table>
                <tr><th>Metric</th><th>Value</th></tr>
                <tr><td>Warning Level</td><td>{ew.warning_level}</td></tr>
                <tr><td>Composite Risk Score</td><td>{(ew.composite_risk_score if ew else 0.0):.4f}</td></tr>
                <tr><td>False Positive Rate</td><td>{(ew.false_positive_rate if ew else 0.0):.4f}</td></tr>
                <tr><td>Time to Critical Horizon (months)</td><td>{ew.time_to_critical_horizon_months}</td></tr>
                <tr><td>Hash</td><td>{ew.warning_hash}</td></tr>
            </table>"""

        score = report.overall_resilience_score

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>Civilization Resilience Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 2em; }}
        h1 {{ color: #2c3e50; }}
        .score {{ font-size: 2em; color: #27ae60; }}
        table {{ border-collapse: collapse; width: 100%; margin-bottom: 1em; }}
        th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
        th {{ background-color: #2c3e50; color: white; }}
    </style>
</head>
<body>
    <h1>Civilization Resilience Report</h1>
    <p><strong>Report ID:</strong> {report.report_id}</p>
    <p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>
    <p><strong>Overall Resilience Score:</strong> <span class="score">{(score if score else 0.0):.4f}</span></p>
    <hr>
    {lc_html}
    {bs_html}
    {cf_html}
    {si_html}
    {tg_html}
    {inf_html}
    {ew_html}
    <hr>
    <p><em>Summary: {report.summary}</em></p>
</body>
</html>"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
        return os.path.abspath(filepath)

    def export_grafana(self, report: CivilizationResilienceReport, filename: str = "resilience_grafana.json") -> str:
        """Export the report as a Grafana dashboard JSON definition.

        Returns:
            Absolute path to the exported file
        """
        self._ensure_output_dir()
        filepath = os.path.join(self.output_dir, filename)

        panels = [
            {
                "title": "Overall Resilience Score",
                "type": "gauge",
                "value": report.overall_resilience_score,
                "max": 100,
            }
        ]

        if report.long_cycle:
            panels.append({
                "title": "Long Cycle Resilience Index",
                "type": "gauge",
                "value": report.long_cycle.long_cycle_resilience_index,
                "max": 100,
            })

        if report.black_swan:
            panels.append({
                "title": "Black Swan Resilience (1 - Impact)",
                "type": "gauge",
                "value": (1.0 - report.black_swan.impact_magnitude),
                "max": 100,
            })

        if report.cascading_failure:
            panels.append({
                "title": "Cascading Containment Effectiveness",
                "type": "gauge",
                "value": report.cascading_failure.containment_effectiveness,
                "max": 100,
            })

        if report.stability_index:
            panels.append({
                "title": "Composite Stability Index",
                "type": "gauge",
                "value": report.stability_index.composite_stability_index,
                "max": 100,
            })

        if report.trans_generational:
            panels.append({
                "title": "Continuity Score",
                "type": "gauge",
                "value": report.trans_generational.continuity_score,
                "max": 100,
            })

        if report.infrastructure_stress:
            panels.append({
                "title": "Infrastructure Resilience (1 - Stress)",
                "type": "gauge",
                "value": (1.0 - report.infrastructure_stress.current_stress_level),
                "max": 100,
            })

        if report.early_warning:
            panels.append({
                "title": "Early Warning Safety (1 - Risk)",
                "type": "gauge",
                "value": (1.0 - report.early_warning.composite_risk_score),
                "max": 100,
            })

        dashboard = {
            "dashboard": {
                "title": f"Civilization Resilience — {report.report_id}",
                "panels": panels,
            }
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(dashboard, f, indent=2)
        return os.path.abspath(filepath)
