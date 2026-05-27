from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Optional

from .schemas import (
    AdaptivePromptEvolution,
    BoundedAutonomousAdaptation,
    ContinuousAdaptationReport,
    OnlineLearningGovernance,
    OperatorCorrectionIngestion,
    PolicyFeedbackOptimization,
    RCAOutcomeReinforcement,
    StrategyConvergenceLearning,
)


class ContinuousAdaptationReporter:
    """Exports continuous adaptation reports in JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str) -> None:
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def export_json(self, report: ContinuousAdaptationReport) -> str:
        filepath = os.path.join(self.output_dir, f"{report.report_id}.json")
        data = report.model_dump(mode="json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return filepath

    def export_markdown(self, report: ContinuousAdaptationReport) -> str:
        filepath = os.path.join(self.output_dir, f"{report.report_id}.md")
        lines: list[str] = []
        lines.append("# ContinuousAdaptation Simulation Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated At:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Adaptation Score:** {report.overall_adaptation_score:.4f}")
        lines.append("")
        if report.summary:
            lines.append(f"**Summary:** {report.summary}")
            lines.append("")

        lines.append("## Details")
        lines.append("")

        # Online Learning Governance
        if report.online_learning_governance is not None:
            g = report.online_learning_governance
            lines.append("### Online Learning Governance")
            lines.append(f"- Learning ID: {g.learning_id}")
            lines.append(f"- Learning Rate: {g.learning_rate:.4f}")
            lines.append(f"- Adaptation Approvals: {g.adaptation_approvals}")
            lines.append(f"- Bounded Adaptation: {g.bounded_adaptation}")
            lines.append("")

        # Adaptive Prompt Evolution
        if report.adaptive_prompt_evolution is not None:
            e = report.adaptive_prompt_evolution
            lines.append("### Adaptive Prompt Evolution")
            lines.append(f"- Evolution ID: {e.evolution_id}")
            lines.append(f"- Evolution Fitness: {e.evolution_fitness:.4f}")
            lines.append(f"- Stability Preserved: {e.stability_preserved}")
            lines.append("")

        # RCA Outcome Reinforcement
        if report.rca_outcome_reinforcement is not None:
            r = report.rca_outcome_reinforcement
            lines.append("### RCA Outcome Reinforcement")
            lines.append(f"- Reinforcement ID: {r.reinforcement_id}")
            lines.append(f"- Reinforcement Score: {r.reinforcement_score:.4f}")
            lines.append(f"- Outcome Verified: {r.outcome_verified}")
            lines.append(f"- Learning Retention: {r.learning_retention:.4f}")
            lines.append("")

        # Policy Feedback Optimization
        if report.policy_feedback_optimization is not None:
            p = report.policy_feedback_optimization
            lines.append("### Policy Feedback Optimization")
            lines.append(f"- Optimization ID: {p.optimization_id}")
            lines.append(f"- Feedback Cycles: {p.feedback_cycles}")
            lines.append(f"- Optimization Gain: {p.optimization_gain:.4f}")
            lines.append(f"- Policy Drift Detected: {p.policy_drift_detected}")
            lines.append("")

        # Operator Correction Ingestion
        if report.operator_correction_ingestion is not None:
            c = report.operator_correction_ingestion
            lines.append("### Operator Correction Ingestion")
            lines.append(f"- Correction ID: {c.correction_id}")
            lines.append(f"- Corrections Ingested: {c.corrections_ingested}")
            lines.append(f"- Correction Acceptance Rate: {c.correction_acceptance_rate:.4f}")
            lines.append("")

        # Strategy Convergence Learning
        if report.strategy_convergence_learning is not None:
            s = report.strategy_convergence_learning
            lines.append("### Strategy Convergence Learning")
            lines.append(f"- Convergence ID: {s.convergence_id}")
            lines.append(f"- Strategy Iterations: {s.strategy_iterations}")
            lines.append(f"- Convergence Score: {s.convergence_score:.4f}")
            lines.append(f"- Convergence Stability: {s.convergence_stability:.4f}")
            lines.append("")

        # Bounded Autonomous Adaptation
        if report.bounded_autonomous_adaptation is not None:
            b = report.bounded_autonomous_adaptation
            lines.append("### Bounded Autonomous Adaptation")
            lines.append(f"- Adaptation ID: {b.adaptation_id}")
            lines.append(f"- Adaptation Safety Score: {b.adaptation_safety_score:.4f}")
            lines.append(f"- Is Bounded: {b.is_bounded}")
            lines.append(f"- Override Triggers: {b.override_triggers}")
            lines.append(f"- Rollback Count: {b.rollback_count}")
            lines.append("")

        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def _add_replay_table(self, report: ContinuousAdaptationReport) -> str:
        rows: list[str] = []
        rows.append("<table>")
        rows.append("<tr><th>Metric</th><th>Value</th></tr>")
        rows.append(f"<tr><td>Report ID</td><td>{report.report_id}</td></tr>")
        rows.append(f"<tr><td>Overall Adaptation Score</td><td>{report.overall_adaptation_score:.4f}</td></tr>")

        if report.rca_outcome_reinforcement is not None:
            r = report.rca_outcome_reinforcement
            rows.append(f"<tr><td>Reinforcement Score</td><td>{r.reinforcement_score:.4f}</td></tr>")

        if report.policy_feedback_optimization is not None:
            p = report.policy_feedback_optimization
            rows.append(f"<tr><td>Optimization Gain</td><td>{p.optimization_gain:.4f}</td></tr>")

        if report.strategy_convergence_learning is not None:
            s = report.strategy_convergence_learning
            rows.append(f"<tr><td>Convergence Score</td><td>{s.convergence_score:.4f}</td></tr>")

        if report.bounded_autonomous_adaptation is not None:
            b = report.bounded_autonomous_adaptation
            rows.append(f"<tr><td>Adaptation Safety Score</td><td>{b.adaptation_safety_score:.4f}</td></tr>")

        rows.append("</table>")
        return "\n".join(rows)

    def export_html(self, report: ContinuousAdaptationReport) -> str:
        filepath = os.path.join(self.output_dir, f"{report.report_id}.html")

        replay_table = self._add_replay_table(report)

        html_parts: list[str] = []
        html_parts.append("<html><head>")
        html_parts.append("<meta charset='utf-8'>")
        html_parts.append("<title>ContinuousAdaptation Simulation Report</title>")
        html_parts.append("<style>")
        html_parts.append("body { font-family: Arial, sans-serif; margin: 20px; }")
        html_parts.append("table { border-collapse: collapse; width: 100%; margin: 20px 0; }")
        html_parts.append("th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }")
        html_parts.append("th { background-color: #4CAF50; color: white; }")
        html_parts.append("tr:nth-child(even) { background-color: #f2f2f2; }")
        html_parts.append("</style>")
        html_parts.append("</head><body>")
        html_parts.append("<h1>ContinuousAdaptation Simulation Report</h1>")
        html_parts.append(replay_table)

        html_parts.append("<h2>Details</h2>")

        # Sections for each component
        if report.online_learning_governance is not None:
            html_parts.append("<h3>Online Learning Governance</h3>")
            html_parts.append(self._add_replay_table(report))

        if report.adaptive_prompt_evolution is not None:
            html_parts.append("<h3>Adaptive Prompt Evolution</h3>")

        if report.rca_outcome_reinforcement is not None:
            html_parts.append("<h3>RCA Outcome Reinforcement</h3>")

        if report.policy_feedback_optimization is not None:
            html_parts.append("<h3>Policy Feedback Optimization</h3>")

        if report.operator_correction_ingestion is not None:
            html_parts.append("<h3>Operator Correction Ingestion</h3>")

        if report.strategy_convergence_learning is not None:
            html_parts.append("<h3>Strategy Convergence Learning</h3>")

        if report.bounded_autonomous_adaptation is not None:
            html_parts.append("<h3>Bounded Autonomous Adaptation</h3>")

        html_parts.append(f"<p><strong>Summary:</strong> {report.summary}</p>")
        html_parts.append("</body></html>")

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(html_parts))
        return filepath
