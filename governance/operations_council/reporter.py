from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Optional

from governance.operations_council.schemas import OperationsCouncilReport


class OperationsCouncilReporter:
    """Exports OperationsCouncil reports to JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str | None = None) -> None:
        self.output_dir = output_dir or os.getcwd()

    def _resolve_path(self, filepath: str | None, ext: str) -> str:
        if filepath:
            return filepath
        ts = datetime.utcnow().strftime("%Y%m%d-%H%M%S")
        return os.path.join(self.output_dir, f"operations_council_report_{ts}.{ext}")

    def export_json(self, report: OperationsCouncilReport, filepath: str | None = None) -> str:
        path = self._resolve_path(filepath, "json")
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            json.dump(report.model_dump(mode="json"), f, indent=2, default=str)
        return path

    def export_markdown(self, report: OperationsCouncilReport, filepath: str | None = None) -> str:
        path = self._resolve_path(filepath, "md")
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        lines: list[str] = []
        lines.append("# OperationsCouncil Simulation Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated At:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Council Score:** {report.overall_council_score:.2f}")
        lines.append("")
        lines.append(f"**Summary:** {report.summary}")
        lines.append("")

        if report.ai_change_review:
            r = report.ai_change_review
            lines.append("## AI Change Review")
            lines.append(f"- Review ID: {r.review_id}")
            lines.append(f"- Changes Reviewed: {r.changes_reviewed}")
            lines.append(f"- Changes Approved: {r.changes_approved}")
            lines.append(f"- Changes Rejected: {r.changes_rejected}")
            lines.append(f"- Completeness: {r.review_completeness:.2f}")
            lines.append(f"- Hash: {r.review_hash}")
            lines.append("")

        if report.monthly_operational_review:
            r = report.monthly_operational_review
            lines.append("## Monthly Operational Review")
            lines.append(f"- Review ID: {r.review_id}")
            lines.append(f"- Month: {r.month_label}")
            lines.append(f"- KPIs Reviewed: {r.kpis_reviewed}")
            lines.append(f"- KPI Pass Rate: {r.kpi_pass_rate:.2f}")
            lines.append(f"- Hash: {r.monthly_hash}")
            lines.append("")

        if report.governance_drift_review:
            r = report.governance_drift_review
            lines.append("## Governance Drift Review")
            lines.append(f"- Drift ID: {r.drift_id}")
            lines.append(f"- Drift Detected: {r.drift_detected}")
            lines.append(f"- Drift Magnitude: {r.drift_magnitude:.2f}")
            lines.append(f"- Policy Deviations: {r.policy_deviations}")
            lines.append(f"- Hash: {r.drift_hash}")
            lines.append("")

        if report.incident_adjudication:
            r = report.incident_adjudication
            lines.append("## Incident Adjudication")
            lines.append(f"- Adjudication ID: {r.adjudication_id}")
            lines.append(f"- Incidents Adjudicated: {r.incidents_adjudicated}")
            lines.append(f"- Adjudication Accuracy: {r.adjudication_accuracy:.2f}")
            lines.append(f"- Appeals Filed: {r.appeals_filed}")
            lines.append(f"- Hash: {r.ruling_hash}")
            lines.append("")

        if report.constitutional_override:
            r = report.constitutional_override
            lines.append("## Constitutional Override")
            lines.append(f"- Override ID: {r.override_id}")
            lines.append(f"- Overrides Requested: {r.overrides_requested}")
            lines.append(f"- Overrides Granted: {r.overrides_granted}")
            lines.append(f"- Executive Signoff: {r.executive_signoff}")
            lines.append(f"- Hash: {r.override_hash}")
            lines.append("")

        if report.council_decision:
            r = report.council_decision
            lines.append("## Council Decision")
            lines.append(f"- Decision ID: {r.decision_id}")
            lines.append(f"- Decisions Made: {r.decisions_made}")
            lines.append(f"- Unanimous Decisions: {r.unanimous_decisions}")
            lines.append(f"- Dissenting Opinions: {r.dissenting_opinions}")
            lines.append(f"- Immutable Record: {r.immutable_record}")
            lines.append(f"- Hash: {r.decision_hash}")
            lines.append("")

        if report.executive_review_schedule:
            r = report.executive_review_schedule
            lines.append("## Executive Review Schedule")
            lines.append(f"- Schedule ID: {r.schedule_id}")
            lines.append(f"- Scheduled Reviews: {r.scheduled_reviews}")
            lines.append(f"- Reviews Completed: {r.reviews_completed}")
            lines.append(f"- Compliance Score: {r.compliance_score:.2f}")
            lines.append(f"- Hash: {r.schedule_hash}")
            lines.append("")

        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        return path

    def export_html(self, report: OperationsCouncilReport, filepath: str | None = None) -> str:
        path = self._resolve_path(filepath, "html")
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        sections_html: list[str] = []

        def _section(title: str, fields: list[tuple[str, str]]) -> str:
            rows = "".join(f"<tr><td>{k}</td><td>{v}</td></tr>" for k, v in fields)
            return f"<h2>{title}</h2><table>{rows}</table>"

        if report.ai_change_review:
            r = report.ai_change_review
            sections_html.append(_section("AI Change Review", [
                ("Review ID", r.review_id),
                ("Changes Reviewed", str(r.changes_reviewed)),
                ("Changes Approved", str(r.changes_approved)),
                ("Changes Rejected", str(r.changes_rejected)),
                ("Completeness", f"{r.review_completeness:.2f}"),
                ("Hash", r.review_hash),
            ]))
        if report.monthly_operational_review:
            r = report.monthly_operational_review
            sections_html.append(_section("Monthly Operational Review", [
                ("Review ID", r.review_id),
                ("Month", r.month_label),
                ("KPIs Reviewed", str(r.kpis_reviewed)),
                ("KPI Pass Rate", f"{r.kpi_pass_rate:.2f}"),
                ("Hash", r.monthly_hash),
            ]))
        if report.governance_drift_review:
            r = report.governance_drift_review
            sections_html.append(_section("Governance Drift Review", [
                ("Drift ID", r.drift_id),
                ("Drift Detected", str(r.drift_detected)),
                ("Drift Magnitude", f"{r.drift_magnitude:.2f}"),
                ("Policy Deviations", str(r.policy_deviations)),
                ("Hash", r.drift_hash),
            ]))
        if report.incident_adjudication:
            r = report.incident_adjudication
            sections_html.append(_section("Incident Adjudication", [
                ("Adjudication ID", r.adjudication_id),
                ("Incidents Adjudicated", str(r.incidents_adjudicated)),
                ("Adjudication Accuracy", f"{r.adjudication_accuracy:.2f}"),
                ("Appeals Filed", str(r.appeals_filed)),
                ("Hash", r.ruling_hash),
            ]))
        if report.constitutional_override:
            r = report.constitutional_override
            sections_html.append(_section("Constitutional Override", [
                ("Override ID", r.override_id),
                ("Overrides Requested", str(r.overrides_requested)),
                ("Overrides Granted", str(r.overrides_granted)),
                ("Executive Signoff", str(r.executive_signoff)),
                ("Hash", r.override_hash),
            ]))
        if report.council_decision:
            r = report.council_decision
            sections_html.append(_section("Council Decision", [
                ("Decision ID", r.decision_id),
                ("Decisions Made", str(r.decisions_made)),
                ("Unanimous Decisions", str(r.unanimous_decisions)),
                ("Dissenting Opinions", str(r.dissenting_opinions)),
                ("Immutable Record", str(r.immutable_record)),
                ("Hash", r.decision_hash),
            ]))
        if report.executive_review_schedule:
            r = report.executive_review_schedule
            sections_html.append(_section("Executive Review Schedule", [
                ("Schedule ID", r.schedule_id),
                ("Scheduled Reviews", str(r.scheduled_reviews)),
                ("Reviews Completed", str(r.reviews_completed)),
                ("Compliance Score", f"{r.compliance_score:.2f}"),
                ("Hash", r.schedule_hash),
            ]))

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>OperationsCouncil Simulation Report</title>
<style>
body {{ font-family: Arial, sans-serif; max-width: 900px; margin: 0 auto; padding: 20px; }}
h1 {{ color: #1a365d; border-bottom: 3px solid #2b6cb0; padding-bottom: 10px; }}
h2 {{ color: #2b6cb0; margin-top: 30px; }}
table {{ border-collapse: collapse; width: 100%; }}
td {{ padding: 6px 12px; border-bottom: 1px solid #e2e8f0; }}
td:first-child {{ font-weight: bold; width: 250px; }}
</style>
</head>
<body>
<h1>OperationsCouncil Simulation Report</h1>
<p><strong>Report ID:</strong> {report.report_id}</p>
<p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>
<p><strong>Overall Council Score:</strong> {report.overall_council_score:.2f}</p>
<p><strong>Summary:</strong> {report.summary}</p>
{"".join(sections_html)}
</body>
</html>"""

        with open(path, "w", encoding="utf-8") as f:
            f.write(html)
        return path
