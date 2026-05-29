"""evaluation/reports/generator.py — export benchmark reports as JSON and Markdown"""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from evaluation.schemas import BenchmarkReport


class ReportGenerator:
    """Generate and export benchmark evaluation reports."""

    def __init__(self, output_dir: str = "evaluation/reports/output"):
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def generate_report_id(self) -> str:
        ts = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
        short_id = str(uuid.uuid4())[:8]
        return f"RCA-EVAL-{ts}-{short_id}"

    def export_json(self, report: BenchmarkReport) -> str:
        """Export report as JSON file. Returns file path."""
        filename = f"{report.report_id}.json"
        filepath = self.output_dir / filename
        data = report.model_dump(mode="json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False, default=str)
        return str(filepath)

    def export_markdown(self, report: BenchmarkReport) -> str:
        """Export report as Markdown file. Returns file path."""
        filename = f"{report.report_id}.md"
        filepath = self.output_dir / filename

        lines = [
            f"# RCA Evaluation Benchmark Report",
            f"",
            f"**Report ID**: {report.report_id}  ",
            f"**Generated**: {report.generated_at.isoformat()}  ",
            f"**Schema Version**: {report.__version__}  ",
            f"",
            f"## Executive Summary",
            f"",
            f"| Metric | Value |",
            f"|---|---|",
            f"| Total Cases | {report.total_cases} |",
            f"| Passed | {report.passed_cases} |",
            f"| Failed | {report.failed_cases} |",
            f"| Pass Rate | {report.pass_rate:.1%} |",
            f"| Aggregate Hallucination Score | {report.aggregate_hallucination_score:.4f} (0=clean) |",
            f"| Aggregate Citation Score | {report.aggregate_citation_score:.4f} (1=perfect) |",
            f"",
            f"{report.summary}",
            f"",
            f"## Hallucination Analysis",
            f"",
            f"| Case | Score | Risk | Hallucinated Claims |",
            f"|---|---|---|---|",
        ]
        for cr in report.case_results:
            risk_emoji = {"none": "OK", "low": "LOW", "medium": "MED", "high": "HIGH"}.get(
                cr.hallucination.risk_level, "?"
            )
            lines.append(
                f"| {cr.case_id} | {cr.hallucination.overall_score:.4f} | {risk_emoji} | "
                f"{len(cr.hallucination.hallucinated_claims)} |"
            )

        lines.extend([
            f"",
            f"## Citation Verification",
            f"",
            f"| Case | Citations | Verified | Orphan | Score |",
            f"|---|---|---|---|---|",
        ])
        for cr in report.case_results:
            lines.append(
                f"| {cr.case_id} | {cr.citation.citations_provided} | "
                f"{cr.citation.citations_verified} | {cr.citation.orphan_citations} | "
                f"{cr.citation.score:.2f} |"
            )

        lines.extend([
            f"",
            f"## Confidence Calibration",
            f"",
            f"| Case | Reported | Actual | Error | Calibrated? |",
            f"|---|---|---|---|---|",
        ])
        for cr in report.case_results:
            cal = "Yes" if cr.calibration.is_calibrated else "No"
            lines.append(
                f"| {cr.case_id} | {cr.calibration.reported_confidence:.2f} | "
                f"{cr.calibration.actual_correctness:.2f} | "
                f"{cr.calibration.calibration_error:.2f} | {cal} |"
            )

        if report.regression:
            lines.extend([
                f"",
                f"## Regression Analysis",
                f"",
                f"**Baseline**: {report.regression.baseline_commit[:12] if report.regression.baseline_commit else 'N/A'}  ",
                f"**Current**: {report.regression.current_commit[:12] if report.regression.current_commit else 'N/A'}  ",
                f"**Regressions Detected**: {'YES' if report.regression.regressions_detected else 'No'}  ",
                f"",
                f"{report.regression.summary}",
                f"",
            ])
            if report.regression.degraded_metrics:
                lines.append("| Degraded Metric | Current | Baseline | Delta % |")
                lines.append("|---|---|---|---|")
                for d in report.regression.degraded_metrics:
                    lines.append(
                        f"| {d['metric']} | {d['current']} | {d['baseline']} | "
                        f"{d['delta_pct']:+.2f}% |"
                    )

        lines.extend([
            f"",
            f"## Aggregate Calibration",
            f"",
            f"| Statistic | Value |",
            f"|---|---|",
            f"| ECE (Expected Calibration Error) | {report.aggregate_calibration.ece:.4f} |",
            f"| MCE (Maximum Calibration Error) | {report.aggregate_calibration.mce:.4f} |",
            f"| Interpretation | {report.aggregate_calibration.interpretation} |",
            f"",
            f"---",
            f"",
            f"*Report generated by Quality AI Copilot RCA Evaluation Framework v{report.__version__}*",
        ])

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return str(filepath)
