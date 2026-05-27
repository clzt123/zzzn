from __future__ import annotations

import json
import os
from typing import Optional

from symbiotic.human_ai_ops.schemas import SymbioticOpsReport


__version__: str = "1.0.0"


class SymbioticOpsReporter:
    """Reporter that exports SymbioticOpsReport to multiple output formats."""

    def __init__(self, output_dir: str) -> None:
        self._output_dir = output_dir
        os.makedirs(self._output_dir, exist_ok=True)

    def export_json(self, report: SymbioticOpsReport) -> str:
        """Export report as JSON file."""
        filepath = os.path.join(self._output_dir, f"symbiotic_ops_{report.report_id}.json")
        payload = report.model_dump(mode="json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, default=str)
        return filepath

    def export_markdown(self, report: SymbioticOpsReport) -> str:
        """Export report as Markdown file."""
        filepath = os.path.join(self._output_dir, f"symbiotic_ops_{report.report_id}.md")
        lines = [
            f"# Symbiotic Operations Report",
            f"",
            f"**Report ID:** `{report.report_id}`",
            f"**Generated:** {report.generated_at.isoformat()}",
            f"**Overall Symbiotic Score:** {report.overall_symbiotic_score:.4f}",
            f"",
            f"## Summary",
            f"",
            f"{report.summary}",
            f"",
        ]

        # Co-Learning
        if report.co_learning:
            cl = report.co_learning
            lines += [
                f"## Operator Co-Learning",
                f"",
                f"| Field | Value |",
                f"|-------|-------|",
                f"| Session ID | `{cl.session_id}` |",
                f"| Operator ID | `{cl.operator_id}` |",
                f"| Skill Focus | {cl.skill_focus} |",
                f"| Learning Gain | {cl.learning_gain:.4f} |",
                f"| Interaction Count | {cl.interaction_count} |",
                f"| Session Hash | `{cl.session_hash}` |",
                f"",
            ]

        # Trust Dynamics
        if report.trust_dynamics:
            td = report.trust_dynamics
            lines += [
                f"## AI Trust Dynamics",
                f"",
                f"| Field | Value |",
                f"|-------|-------|",
                f"| Model ID | `{td.model_id}` |",
                f"| Operator ID | `{td.operator_id}` |",
                f"| Trust Score | {td.trust_score:.4f} |",
                f"| Trust Volatility | {td.trust_volatility:.4f} |",
                f"| Calibration Events | {td.calibration_events} |",
                f"| Trust Hash | `{td.trust_hash}` |",
                f"",
            ]

        # Cognitive Load
        if report.cognitive_load:
            clm = report.cognitive_load
            lines += [
                f"## Cognitive Load",
                f"",
                f"| Field | Value |",
                f"|-------|-------|",
                f"| Measurement ID | `{clm.measurement_id}` |",
                f"| Operator ID | `{clm.operator_id}` |",
                f"| Task Complexity | {clm.task_complexity:.4f} |",
                f"| Cognitive Load Index | {clm.cognitive_load_index:.4f} |",
                f"| Attention Demand | {clm.attention_demand:.4f} |",
                f"| Load Hash | `{clm.load_hash}` |",
                f"",
            ]

        # Explainability
        if report.explainability:
            ea = report.explainability
            lines += [
                f"## Explainability Augmentation",
                f"",
                f"| Field | Value |",
                f"|-------|-------|",
                f"| Augmentation ID | `{ea.augmentation_id}` |",
                f"| Explanation Type | {ea.explanation_type} |",
                f"| Clarity Score | {ea.clarity_score:.4f} |",
                f"| Operator Comprehension | {ea.operator_comprehension:.4f} |",
                f"| Augmentation Effectiveness | {ea.augmentation_effectiveness:.4f} |",
                f"| Augmentation Hash | `{ea.augmentation_hash}` |",
                f"",
            ]

        # Decision Coevolution
        if report.decision_coevolution:
            dc = report.decision_coevolution
            lines += [
                f"## Decision Coevolution",
                f"",
                f"| Field | Value |",
                f"|-------|-------|",
                f"| Coevolution ID | `{dc.coevolution_id}` |",
                f"| Decision Domain | {dc.decision_domain} |",
                f"| Human Accuracy | {dc.human_accuracy:.4f} |",
                f"| AI Accuracy | {dc.ai_accuracy:.4f} |",
                f"| Joint Accuracy | {dc.joint_accuracy:.4f} |",
                f"| Synergy Gain | {dc.synergy_gain:.4f} |",
                f"| Coevolution Hash | `{dc.coevolution_hash}` |",
                f"",
            ]

        # Performance
        if report.performance:
            pm = report.performance
            lines += [
                f"## Symbiotic Performance",
                f"",
                f"| Field | Value |",
                f"|-------|-------|",
                f"| Metric ID | `{pm.metric_id}` |",
                f"| Metric Name | {pm.metric_name} |",
                f"| Human-Only Perf | {pm.human_only_performance:.4f} |",
                f"| AI-Only Perf | {pm.ai_only_performance:.4f} |",
                f"| Symbiotic Perf | {pm.symbiotic_performance:.4f} |",
                f"| Performance Boost | {pm.performance_boost:.4f} |",
                f"| Metric Hash | `{pm.metric_hash}` |",
                f"",
            ]

        # Trust Calibration
        if report.trust_calibration:
            tc = report.trust_calibration
            lines += [
                f"## Trust Calibration",
                f"",
                f"| Field | Value |",
                f"|-------|-------|",
                f"| Calibration ID | `{tc.calibration_id}` |",
                f"| Operator ID | `{tc.operator_id}` |",
                f"| Trust Before | {tc.trust_before:.4f} |",
                f"| Trust After | {tc.trust_after:.4f} |",
                f"| Calibration Trigger | {tc.calibration_trigger} |",
                f"| Calibration Hash | `{tc.calibration_hash}` |",
                f"",
            ]

        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def export_html(self, report: SymbioticOpsReport) -> str:
        """Export report as HTML file."""
        filepath = os.path.join(self._output_dir, f"symbiotic_ops_{report.report_id}.html")

        cl = report.co_learning
        td = report.trust_dynamics
        clm = report.cognitive_load
        ea = report.explainability
        dc = report.decision_coevolution
        pm = report.performance
        tc = report.trust_calibration

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Symbiotic Ops Report - {report.report_id}</title>
<style>
  body {{ font-family: system-ui, sans-serif; margin: 2rem; background: #f5f5f5; color: #222; }}
  h1 {{ color: #1a365d; }}
  h2 {{ color: #2b6cb0; border-bottom: 2px solid #bee3f8; padding-bottom: 0.25rem; margin-top: 2rem; }}
  table {{ border-collapse: collapse; width: 100%; max-width: 800px; margin: 0.75rem 0 1.5rem; }}
  th, td {{ text-align: left; padding: 0.5rem 0.75rem; border: 1px solid #e2e8f0; }}
  th {{ background: #edf2f7; font-weight: 600; }}
  .score {{ font-size: 1.25rem; font-weight: 700; color: #2c7a7b; }}
  .summary {{ background: #fffaf0; border: 1px solid #fbd38d; padding: 1rem; border-radius: 6px; margin: 1rem 0; }}
</style>
</head>
<body>
<h1>Symbiotic Operations Report</h1>
<div class="summary">
  <strong>Report ID:</strong> <code>{report.report_id}</code><br>
  <strong>Generated:</strong> {report.generated_at.isoformat()}<br>
  <strong>Overall Symbiotic Score:</strong> <span class="score">{(report.overall_symbiotic_score):.4f}</span>
</div>

<h2>Summary</h2>
<p>{report.summary}</p>

<h2>Operator Co-Learning</h2>
<table>
  <tr><th>Field</th><th>Value</th></tr>
  <tr><td>Session ID</td><td><code>{(cl.session_id if cl else 'N/A')}</code></td></tr>
  <tr><td>Operator ID</td><td>{(cl.operator_id if cl else 'N/A')}</td></tr>
  <tr><td>Skill Focus</td><td>{(cl.skill_focus if cl else 'N/A')}</td></tr>
  <tr><td>Learning Gain</td><td>{(cl.learning_gain if cl else 0.0):.4f}</td></tr>
  <tr><td>Interaction Count</td><td>{(cl.interaction_count if cl else 0)}</td></tr>
  <tr><td>Session Hash</td><td><code>{(cl.session_hash if cl else 'N/A')}</code></td></tr>
</table>

<h2>AI Trust Dynamics</h2>
<table>
  <tr><th>Field</th><th>Value</th></tr>
  <tr><td>Model ID</td><td><code>{(td.model_id if td else 'N/A')}</code></td></tr>
  <tr><td>Operator ID</td><td>{(td.operator_id if td else 'N/A')}</td></tr>
  <tr><td>Trust Score</td><td>{(td.trust_score if td else 0.0):.4f}</td></tr>
  <tr><td>Trust Volatility</td><td>{(td.trust_volatility if td else 0.0):.4f}</td></tr>
  <tr><td>Calibration Events</td><td>{(td.calibration_events if td else 0)}</td></tr>
  <tr><td>Trust Hash</td><td><code>{(td.trust_hash if td else 'N/A')}</code></td></tr>
</table>

<h2>Cognitive Load</h2>
<table>
  <tr><th>Field</th><th>Value</th></tr>
  <tr><td>Measurement ID</td><td><code>{(clm.measurement_id if clm else 'N/A')}</code></td></tr>
  <tr><td>Operator ID</td><td>{(clm.operator_id if clm else 'N/A')}</td></tr>
  <tr><td>Task Complexity</td><td>{(clm.task_complexity if clm else 0.0):.4f}</td></tr>
  <tr><td>Cognitive Load Index</td><td>{(clm.cognitive_load_index if clm else 0.0):.4f}</td></tr>
  <tr><td>Attention Demand</td><td>{(clm.attention_demand if clm else 0.0):.4f}</td></tr>
  <tr><td>Load Hash</td><td><code>{(clm.load_hash if clm else 'N/A')}</code></td></tr>
</table>

<h2>Explainability Augmentation</h2>
<table>
  <tr><th>Field</th><th>Value</th></tr>
  <tr><td>Augmentation ID</td><td><code>{(ea.augmentation_id if ea else 'N/A')}</code></td></tr>
  <tr><td>Explanation Type</td><td>{(ea.explanation_type if ea else 'N/A')}</td></tr>
  <tr><td>Clarity Score</td><td>{(ea.clarity_score if ea else 0.0):.4f}</td></tr>
  <tr><td>Operator Comprehension</td><td>{(ea.operator_comprehension if ea else 0.0):.4f}</td></tr>
  <tr><td>Augmentation Effectiveness</td><td>{(ea.augmentation_effectiveness if ea else 0.0):.4f}</td></tr>
  <tr><td>Augmentation Hash</td><td><code>{(ea.augmentation_hash if ea else 'N/A')}</code></td></tr>
</table>

<h2>Decision Coevolution</h2>
<table>
  <tr><th>Field</th><th>Value</th></tr>
  <tr><td>Coevolution ID</td><td><code>{(dc.coevolution_id if dc else 'N/A')}</code></td></tr>
  <tr><td>Decision Domain</td><td>{(dc.decision_domain if dc else 'N/A')}</td></tr>
  <tr><td>Human Accuracy</td><td>{(dc.human_accuracy if dc else 0.0):.4f}</td></tr>
  <tr><td>AI Accuracy</td><td>{(dc.ai_accuracy if dc else 0.0):.4f}</td></tr>
  <tr><td>Joint Accuracy</td><td>{(dc.joint_accuracy if dc else 0.0):.4f}</td></tr>
  <tr><td>Synergy Gain</td><td>{(dc.synergy_gain if dc else 0.0):.4f}</td></tr>
  <tr><td>Coevolution Hash</td><td><code>{(dc.coevolution_hash if dc else 'N/A')}</code></td></tr>
</table>

<h2>Symbiotic Performance</h2>
<table>
  <tr><th>Field</th><th>Value</th></tr>
  <tr><td>Metric ID</td><td><code>{(pm.metric_id if pm else 'N/A')}</code></td></tr>
  <tr><td>Metric Name</td><td>{(pm.metric_name if pm else 'N/A')}</td></tr>
  <tr><td>Human-Only Perf</td><td>{(pm.human_only_performance if pm else 0.0):.4f}</td></tr>
  <tr><td>AI-Only Perf</td><td>{(pm.ai_only_performance if pm else 0.0):.4f}</td></tr>
  <tr><td>Symbiotic Perf</td><td>{(pm.symbiotic_performance if pm else 0.0):.4f}</td></tr>
  <tr><td>Performance Boost</td><td>{(pm.performance_boost if pm else 0.0):.4f}</td></tr>
  <tr><td>Metric Hash</td><td><code>{(pm.metric_hash if pm else 'N/A')}</code></td></tr>
</table>

<h2>Trust Calibration</h2>
<table>
  <tr><th>Field</th><th>Value</th></tr>
  <tr><td>Calibration ID</td><td><code>{(tc.calibration_id if tc else 'N/A')}</code></td></tr>
  <tr><td>Operator ID</td><td>{(tc.operator_id if tc else 'N/A')}</td></tr>
  <tr><td>Trust Before</td><td>{(tc.trust_before if tc else 0.0):.4f}</td></tr>
  <tr><td>Trust After</td><td>{(tc.trust_after if tc else 0.0):.4f}</td></tr>
  <tr><td>Calibration Trigger</td><td>{(tc.calibration_trigger if tc else 'N/A')}</td></tr>
  <tr><td>Calibration Hash</td><td><code>{(tc.calibration_hash if tc else 'N/A')}</code></td></tr>
</table>

</body>
</html>"""

        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
        return filepath

    def export_grafana(self, report: SymbioticOpsReport) -> str:
        """Export report as Grafana dashboard JSON."""
        filepath = os.path.join(self._output_dir, f"symbiotic_ops_{report.report_id}_grafana.json")

        cl = report.co_learning
        td = report.trust_dynamics
        clm = report.cognitive_load
        ea = report.explainability
        dc = report.decision_coevolution
        pm = report.performance
        tc = report.trust_calibration

        panels = [
            {
                "title": "Learning Gain",
                "type": "gauge",
                "value": round((cl.learning_gain if cl else 0.0) * 100, 1),
                "max": 100,
            },
            {
                "title": "Trust Score",
                "type": "gauge",
                "value": round((td.trust_score if td else 0.0) * 100, 1),
                "max": 100,
            },
            {
                "title": "Cognitive Load Index",
                "type": "gauge",
                "value": round((clm.cognitive_load_index if clm else 0.0) * 100, 1),
                "max": 100,
            },
            {
                "title": "Augmentation Effectiveness",
                "type": "gauge",
                "value": round((ea.augmentation_effectiveness if ea else 0.0) * 100, 1),
                "max": 100,
            },
            {
                "title": "Synergy Gain",
                "type": "gauge",
                "value": round((dc.synergy_gain if dc else 0.0) * 100, 1),
                "max": 100,
            },
            {
                "title": "Performance Boost",
                "type": "gauge",
                "value": round((pm.performance_boost if pm else 0.0) * 100, 1),
                "max": 100,
            },
            {
                "title": "Trust Calibration Delta",
                "type": "gauge",
                "value": round(
                    abs(
                        (tc.trust_after if tc else 0.0)
                        - (tc.trust_before if tc else 0.0)
                    )
                    * 100,
                    1,
                ),
                "max": 100,
            },
            {
                "title": "Overall Symbiotic Score",
                "type": "gauge",
                "value": round(report.overall_symbiotic_score * 100, 1),
                "max": 100,
            },
        ]

        dashboard = {
            "dashboard": {
                "title": f"Symbiotic Ops - {report.report_id}",
                "panels": panels,
            }
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(dashboard, f, indent=2, default=str)
        return filepath
