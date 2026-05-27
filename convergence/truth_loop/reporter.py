from __future__ import annotations

import hashlib
import json
import os
import uuid
from datetime import datetime
from typing import Any

from .schemas import TruthLoopReport


class TruthLoopReporter:
    """Generates JSON, MD, and HTML reports for TruthLoop assessments."""

    def __init__(self, output_dir: str | None = None) -> None:
        self._output_dir = output_dir or os.getcwd()

    def _ensure_dir(self) -> None:
        os.makedirs(self._output_dir, exist_ok=True)

    def generate_json(self, report: TruthLoopReport) -> str:
        self._ensure_dir()
        data = report.model_dump(mode="json")
        filepath = os.path.join(self._output_dir, f"{report.report_id}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return filepath

    def generate_md(self, report: TruthLoopReport) -> str:
        self._ensure_dir()
        lines: list[str] = []
        lines.append(f"# TruthLoop Simulation Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}  ")
        lines.append(f"**Generated At:** {report.generated_at.isoformat()}  ")
        lines.append(f"**Overall Truth Loop Score:** {(report.overall_truth_loop_score * 100):.2f}%  ")
        lines.append("")

        mt = report.mes_truth_ingestion
        if mt:
            lines.append("## MES Truth Ingestion")
            lines.append(f"- Ingestion ID: {mt.ingestion_id}")
            lines.append(f"- Truth Events: {mt.truth_events}")
            lines.append(f"- Truth Accuracy: {(mt.truth_accuracy * 100):.2f}%")
            lines.append(f"- MES Sources: {', '.join(mt.mes_sources) if mt.mes_sources else 'none'}")
            lines.append(f"- Truth Hash: {mt.truth_hash}")
            lines.append(f"- Latency: {(mt.ingestion_latency_ms if mt else 0.0):.2f} ms")
            lines.append("")

        of = report.operator_feedback_ingestion
        if of:
            lines.append("## Operator Feedback Ingestion")
            lines.append(f"- Feedback ID: {of.feedback_id}")
            lines.append(f"- Feedback Count: {of.feedback_count}")
            lines.append(f"- Acceptance Rate: {(of.feedback_acceptance_rate * 100):.2f}%")
            lines.append(f"- Labels: {', '.join(of.feedback_labels) if of.feedback_labels else 'none'}")
            lines.append(f"- Feedback Hash: {of.feedback_hash}")
            lines.append("")

        do = report.delayed_outcome_reconciliation
        if do:
            lines.append("## Delayed Outcome Reconciliation")
            lines.append(f"- Reconciliation ID: {do.reconciliation_id}")
            lines.append(f"- Delayed Outcomes: {do.delayed_outcomes}")
            lines.append(f"- Reconciled Count: {do.reconciled_count}")
            lines.append(f"- Reconciliation Rate: {(do.reconciliation_rate * 100):.2f}%")
            lines.append(f"- Reconciliation Hash: {do.reconciliation_hash}")
            lines.append(f"- Avg Lag: {(do.avg_lag_days if do else 0.0):.2f} days")
            lines.append("")

        re = report.recommendation_effectiveness
        if re:
            lines.append("## Recommendation Effectiveness")
            lines.append(f"- Effectiveness ID: {re.effectiveness_id}")
            lines.append(f"- Evaluated: {re.recommendations_evaluated}")
            lines.append(f"- Effective: {re.effective_recommendations}")
            lines.append(f"- Score: {(re.effectiveness_score * 100):.2f}%")
            lines.append(f"- Evaluation Hash: {re.evaluation_hash}")
            lines.append(f"- Trend: {', '.join(re.effectiveness_trend) if re.effectiveness_trend else 'none'}")
            lines.append("")

        cv = report.long_horizon_causal_validation
        if cv:
            lines.append("## Long-Horizon Causal Validation")
            lines.append(f"- Validation ID: {cv.validation_id}")
            lines.append(f"- Causal Hypotheses: {cv.causal_hypotheses}")
            lines.append(f"- Validated: {cv.validated_hypotheses}")
            lines.append(f"- Confidence: {(cv.validation_confidence * 100):.2f}%")
            lines.append(f"- Causal Hash Chain: {cv.causal_hash_chain}")
            lines.append(f"- Horizon: {(cv.horizon_days if cv else 0.0):.2f} days")
            lines.append("")

        tc = report.truth_convergence
        if tc:
            lines.append("## Truth Convergence")
            lines.append(f"- Convergence ID: {tc.convergence_id}")
            lines.append(f"- Convergence Rate: {(tc.convergence_rate * 100):.2f}%")
            lines.append(f"- Divergence Episodes: {tc.divergence_episodes}")
            lines.append(f"- Timeline: {', '.join(tc.convergence_timeline) if tc.convergence_timeline else 'none'}")
            lines.append(f"- Convergence Hash: {tc.convergence_hash}")
            lines.append(f"- Stable Convergence: {tc.stable_convergence}")
            lines.append("")

        cl = report.causal_linkage_trace
        if cl:
            lines.append("## Causal Linkage Trace")
            lines.append(f"- Trace ID: {cl.trace_id}")
            lines.append(f"- Causal Links: {cl.causal_links}")
            lines.append(f"- Verified Links: {cl.verified_links}")
            lines.append(f"- Linkage Strength: {(cl.linkage_strength * 100):.2f}%")
            lines.append(f"- Trace Hash Chain: {cl.trace_hash_chain}")
            lines.append(f"- Lineage: {', '.join(cl.linkage_lineage) if cl.linkage_lineage else 'none'}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append(report.summary)
            lines.append("")

        content = "\n".join(lines)
        filepath = os.path.join(self._output_dir, f"{report.report_id}.md")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def generate_html(self, report: TruthLoopReport) -> str:
        self._ensure_dir()

        mt_accuracy = (report.mes_truth_ingestion.truth_accuracy * 100) if report.mes_truth_ingestion else 0.0
        of_rate = (report.operator_feedback_ingestion.feedback_acceptance_rate * 100) if report.operator_feedback_ingestion else 0.0
        do_rate = (report.delayed_outcome_reconciliation.reconciliation_rate * 100) if report.delayed_outcome_reconciliation else 0.0
        re_score = (report.recommendation_effectiveness.effectiveness_score * 100) if report.recommendation_effectiveness else 0.0
        cv_conf = (report.long_horizon_causal_validation.validation_confidence * 100) if report.long_horizon_causal_validation else 0.0
        tc_rate = (report.truth_convergence.convergence_rate * 100) if report.truth_convergence else 0.0
        cl_str = (report.causal_linkage_trace.linkage_strength * 100) if report.causal_linkage_trace else 0.0

        overall_pct = report.overall_truth_loop_score * 100

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>TruthLoop Simulation Report</title>
<style>
body {{ font-family: Arial, sans-serif; max-width: 960px; margin: 0 auto; padding: 20px; color: #333; }}
h1 {{ color: #1a5276; border-bottom: 2px solid #1a5276; padding-bottom: 10px; }}
h2 {{ color: #2c3e50; margin-top: 30px; }}
table {{ border-collapse: collapse; width: 100%; margin: 10px 0; }}
th, td {{ border: 1px solid #ddd; padding: 8px; text-align: left; }}
th {{ background-color: #f2f2f2; }}
tr:hover {{ background-color: #f5f5f5; }}
.score {{ font-size: 1.2em; font-weight: bold; }}
.meta {{ color: #666; font-size: 0.9em; }}
.summary {{ background-color: #eaf2f8; padding: 15px; border-radius: 5px; margin-top: 20px; }}
</style>
</head>
<body>
<h1>TruthLoop Simulation Report</h1>
<p class="meta">Report ID: {report.report_id}</p>
<p class="meta">Generated At: {report.generated_at.isoformat()}</p>
<p class="score">Overall Truth Loop Score: {overall_pct:.2f}%</p>

<h2>Metrics Summary</h2>
<table>
<tr><th>Metric</th><th>Value</th></tr>
<tr><td>MES Truth Accuracy</td><td>{mt_accuracy:.2f}%</td></tr>
<tr><td>Feedback Acceptance Rate</td><td>{of_rate:.2f}%</td></tr>
<tr><td>Reconciliation Rate</td><td>{do_rate:.2f}%</td></tr>
<tr><td>Recommendation Effectiveness</td><td>{re_score:.2f}%</td></tr>
<tr><td>Causal Validation Confidence</td><td>{cv_conf:.2f}%</td></tr>
<tr><td>Truth Convergence Rate</td><td>{tc_rate:.2f}%</td></tr>
<tr><td>Causal Linkage Strength</td><td>{cl_str:.2f}%</td></tr>
</table>
"""

        if report.summary:
            html += f'<div class="summary"><strong>Summary:</strong> {report.summary}</div>\n'

        html += "</body>\n</html>"

        filepath = os.path.join(self._output_dir, f"{report.report_id}.html")
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
        return filepath

    def generate_all(self, report: TruthLoopReport) -> dict[str, str]:
        return {
            "json": self.generate_json(report),
            "md": self.generate_md(report),
            "html": self.generate_html(report),
        }
