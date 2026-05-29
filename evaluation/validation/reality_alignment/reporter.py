from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Optional

from .schemas import (
    ConfidenceCalibration,
    DelayedOutcomeValidation,
    HallucinationRealityReconciliation,
    OperationalAlignmentMetrics,
    OutcomeTruthVerification,
    ProductionTruthScoring,
    RealityAlignmentReport,
    RecommendationCorrectnessTracking,
)


class RealityAlignmentReporter:
    """Exports RealityAlignmentReport to JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str) -> None:
        self.output_dir = output_dir
        os.makedirs(self.output_dir, exist_ok=True)

    def _serialize_report(self, report: RealityAlignmentReport) -> dict[str, Any]:
        return report.model_dump(mode="json")

    def export_json(self, report: RealityAlignmentReport) -> str:
        path = os.path.join(self.output_dir, f"{report.report_id}.json")
        data = self._serialize_report(report)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return path

    def export_markdown(self, report: RealityAlignmentReport) -> str:
        path = os.path.join(self.output_dir, f"{report.report_id}.md")
        lines: list[str] = []
        lines.append("# RealityAlignment Simulation Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated At:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Alignment Score:** {report.overall_alignment_score:.2f}")
        lines.append("")
        lines.append(f"**Summary:** {report.summary}")
        lines.append("")

        sections: list[tuple[str, Any, list[str]]] = [
            ("Hallucination Reality Reconciliation", report.hallucination_reality_reconciliation, [
                ("Reconciliation Score", lambda o: f"{o.reconciliation_score:.2f}" if o else "N/A"),
                ("Verified Truths", lambda o: str(o.verified_truths) if o else "N/A"),
                ("Hallucination Flags", lambda o: ", ".join(o.hallucination_flags) if o and o.hallucination_flags else "None"),
                ("Hash", lambda o: o.reconciliation_hash if o else "N/A"),
            ]),
            ("Outcome Truth Verification", report.outcome_truth_verification, [
                ("Verification Accuracy", lambda o: f"{o.verification_accuracy:.2f}" if o else "N/A"),
                ("Outcomes Verified", lambda o: str(o.outcomes_verified) if o else "N/A"),
                ("False Positive Rate", lambda o: f"{o.false_positive_rate:.2f}" if o else "N/A"),
                ("Truth Confidence", lambda o: f"{o.truth_confidence:.2f}" if o else "N/A"),
            ]),
            ("Production Truth Scoring", report.production_truth_scoring, [
                ("Production Truth Score", lambda o: f"{o.production_truth_score:.2f}" if o else "N/A"),
                ("Evidence Strength", lambda o: f"{o.evidence_strength:.2f}" if o else "N/A"),
                ("Truth Decay Rate", lambda o: f"{o.truth_decay_rate:.2f}" if o else "N/A"),
                ("Last Verified Hash", lambda o: o.last_verified_hash if o else "N/A"),
            ]),
            ("Recommendation Correctness Tracking", report.recommendation_correctness_tracking, [
                ("Correctness Rate", lambda o: f"{o.correctness_rate:.2f}" if o else "N/A"),
                ("Recommendations Tracked", lambda o: str(o.recommendations_tracked) if o else "N/A"),
                ("False Recommendations", lambda o: str(o.false_recommendations) if o else "N/A"),
                ("Tracking Lineage", lambda o: ", ".join(o.tracking_lineage) if o and o.tracking_lineage else "None"),
            ]),
            ("Delayed Outcome Validation", report.delayed_outcome_validation, [
                ("Outcome Match Rate", lambda o: f"{o.outcome_match_rate:.2f}" if o else "N/A"),
                ("Delayed Validations", lambda o: str(o.delayed_validations) if o else "N/A"),
                ("Validation Lag (ms)", lambda o: f"{o.validation_lag_ms:.2f}" if o else "N/A"),
                ("Delayed Verdicts", lambda o: ", ".join(o.delayed_verdicts) if o and o.delayed_verdicts else "None"),
            ]),
            ("Operational Alignment Metrics", report.operational_alignment_metrics, [
                ("Alignment Score", lambda o: f"{o.alignment_score:.2f}" if o else "N/A"),
                ("Correction Velocity", lambda o: f"{o.correction_velocity:.2f}" if o else "N/A"),
                ("Misalignment Gaps", lambda o: ", ".join(o.misalignment_gaps) if o and o.misalignment_gaps else "None"),
                ("Alignment Hash", lambda o: o.alignment_hash if o else "N/A"),
            ]),
            ("Confidence Calibration", report.confidence_calibration, [
                ("Calibrated Confidence", lambda o: f"{o.calibrated_confidence:.2f}" if o else "N/A"),
                ("Overconfidence Penalty", lambda o: f"{o.overconfidence_penalty:.2f}" if o else "N/A"),
                ("Calibration Samples", lambda o: str(o.calibration_samples) if o else "N/A"),
                ("Well Calibrated", lambda o: "Yes" if (o and o.is_well_calibrated) else "No"),
            ]),
        ]

        for title, obj, fields in sections:
            lines.append(f"## {title}")
            lines.append("")
            for field_name, getter in fields:
                lines.append(f"- **{field_name}:** {getter(obj)}")
            lines.append("")

        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return path

    def _add_replay_table(self, report: RealityAlignmentReport) -> str:
        rows: list[str] = []

        def _row(label: str, value: str) -> str:
            return f"<tr><td><strong>{label}</strong></td><td>{value}</td></tr>"

        h = report.hallucination_reality_reconciliation
        rows.append(_row("Reconciliation Score", f"{(h.reconciliation_score if h else 0.0):.2f}"))
        rows.append(_row("Verified Truths", str(h.verified_truths if h else 0)))
        rows.append(_row("Hallucination Flags", ", ".join(h.hallucination_flags) if h and h.hallucination_flags else "None"))

        ot = report.outcome_truth_verification
        rows.append(_row("Verification Accuracy", f"{(ot.verification_accuracy if ot else 0.0):.2f}"))
        rows.append(_row("Outcomes Verified", str(ot.outcomes_verified if ot else 0)))
        rows.append(_row("False Positive Rate", f"{(ot.false_positive_rate if ot else 0.0):.2f}"))
        rows.append(_row("Truth Confidence", f"{(ot.truth_confidence if ot else 0.0):.2f}"))

        pt = report.production_truth_scoring
        rows.append(_row("Production Truth Score", f"{(pt.production_truth_score if pt else 0.0):.2f}"))
        rows.append(_row("Evidence Strength", f"{(pt.evidence_strength if pt else 0.0):.2f}"))
        rows.append(_row("Truth Decay Rate", f"{(pt.truth_decay_rate if pt else 0.0):.2f}"))

        rc = report.recommendation_correctness_tracking
        rows.append(_row("Correctness Rate", f"{(rc.correctness_rate if rc else 0.0):.2f}"))
        rows.append(_row("Recommendations Tracked", str(rc.recommendations_tracked if rc else 0)))
        rows.append(_row("False Recommendations", str(rc.false_recommendations if rc else 0)))

        do = report.delayed_outcome_validation
        rows.append(_row("Outcome Match Rate", f"{(do.outcome_match_rate if do else 0.0):.2f}"))
        rows.append(_row("Delayed Validations", str(do.delayed_validations if do else 0)))
        rows.append(_row("Validation Lag (ms)", f"{(do.validation_lag_ms if do else 0.0):.2f}"))

        oa = report.operational_alignment_metrics
        rows.append(_row("Alignment Score", f"{(oa.alignment_score if oa else 0.0):.2f}"))
        rows.append(_row("Correction Velocity", f"{(oa.correction_velocity if oa else 0.0):.2f}"))
        rows.append(_row("Misalignment Gaps", ", ".join(oa.misalignment_gaps) if oa and oa.misalignment_gaps else "None"))

        cc = report.confidence_calibration
        rows.append(_row("Calibrated Confidence", f"{(cc.calibrated_confidence if cc else 0.0):.2f}"))
        rows.append(_row("Overconfidence Penalty", f"{(cc.overconfidence_penalty if cc else 0.0):.2f}"))
        rows.append(_row("Calibration Samples", str(cc.calibration_samples if cc else 0)))

        return f"<table>\n<tbody>\n{''.join(rows)}</tbody>\n</table>"

    def export_html(self, report: RealityAlignmentReport) -> str:
        path = os.path.join(self.output_dir, f"{report.report_id}.html")
        replay_table = self._add_replay_table(report)

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <title>RealityAlignment Simulation Report</title>
    <style>
        body {{ font-family: Arial, sans-serif; margin: 40px; }}
        table {{ border-collapse: collapse; width: 100%; }}
        td {{ padding: 8px; border: 1px solid #ddd; }}
        h1 {{ color: #333; }}
    </style>
</head>
<body>
    <h1>RealityAlignment Simulation Report</h1>
    <p><strong>Report ID:</strong> {report.report_id}</p>
    <p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>
    <p><strong>Overall Alignment Score:</strong> {report.overall_alignment_score:.2f}</p>
    <p><strong>Summary:</strong> {report.summary}</p>
    {replay_table}
</body>
</html>"""
        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        return path
