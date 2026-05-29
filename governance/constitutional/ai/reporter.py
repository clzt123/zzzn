"""ConstitutionalAIReporter — exports constitutional AI reports in multiple formats."""
from __future__ import annotations

import json
from typing import Any

from governance.constitutional.ai.schemas import ConstitutionalAIReport


class ConstitutionalAIReporter:
    """Exports ConstitutionalAIReport objects in JSON, Markdown, HTML, and Grafana JSON."""

    def export_json(self, report: ConstitutionalAIReport, indent: int = 2) -> str:
        """Export the report as a JSON string.

        Parameters
        ----------
        report : ConstitutionalAIReport
        indent : int

        Returns
        -------
        str
        """
        return json.dumps(_model_to_dict(report), indent=indent, default=str)

    def export_markdown(self, report: ConstitutionalAIReport) -> str:
        """Export the report as a Markdown string.

        Parameters
        ----------
        report : ConstitutionalAIReport

        Returns
        -------
        str
        """
        lines: list[str] = []
        lines.append(f"# Constitutional AI Report")
        lines.append(f"")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated At:** {report.generated_at}")
        lines.append(f"**Overall Score:** {report.overall_constitutional_score}")
        lines.append(f"")
        lines.append(f"## Summary")
        lines.append(f"")
        lines.append(report.summary)
        lines.append(f"")

        if report.constitution:
            lines.append(f"## Constitution")
            lines.append(f"")
            lines.append(
                f"- **ID:** {report.constitution.constitution_id}  "
            )
            lines.append(
                f"- **Version:** {report.constitution.version}  "
            )
            lines.append(
                f"- **Articles:** {len(report.constitution.articles)}  "
            )
            lines.append(
                f"- **Alignment Score:** {report.constitution.alignment_score}  "
            )
            lines.append(f"")

        if report.validations:
            lines.append(f"## Validations")
            lines.append(f"")
            for v in report.validations:
                lines.append(
                    f"- {v.validation_type}: passed={v.checks_passed}, "
                    f"failed={v.checks_failed}, score={v.validation_score}"
                )
                for issue in v.issues:
                    lines.append(f"  - *{issue}*")
            lines.append(f"")

        if report.mutations:
            lines.append(f"## Mutations")
            lines.append(f"")
            for m in report.mutations:
                lines.append(
                    f"- `{m.mutation_type}`: approved={m.approved}, "
                    f"score={m.mutation_score}"
                )
            lines.append(f"")

        if report.rollbacks:
            lines.append(f"## Rollbacks")
            lines.append(f"")
            for r in report.rollbacks:
                lines.append(
                    f"- target={r.target_version}, reason={r.rollback_reason}"
                )
            lines.append(f"")

        if report.stability:
            lines.append(f"## Stability")
            lines.append(f"")
            lines.append(
                f"- alignment_score={report.stability.alignment_score}, "
                f"drift_detected={report.stability.drift_detected}, "
                f"stability_margin={report.stability.stability_margin}"
            )
            lines.append(f"")

        if report.drifts:
            lines.append(f"## Drifts")
            lines.append(f"")
            for d in report.drifts:
                lines.append(
                    f"- {d.previous_version} -> {d.current_version}: "
                    f"{d.drift_direction} ({d.drift_magnitude})"
                )
            lines.append(f"")

        return "\n".join(lines)

    def export_html(self, report: ConstitutionalAIReport) -> str:
        """Export the report as an HTML string.

        Parameters
        ----------
        report : ConstitutionalAIReport

        Returns
        -------
        str
        """
        md = self.export_markdown(report)
        html: str = (
            "<html><head><meta charset='utf-8'>"
            "<title>Constitutional AI Report</title>"
            "<style>body{font-family:sans-serif;max-width:800px;margin:0 auto;padding:2em;}</style>"
            "</head><body>"
        )
        html += "<pre>" + md + "</pre>"
        html += "</body></html>"
        return html

    def export_grafana_json(self, report: ConstitutionalAIReport) -> str:
        """Export the report as a Grafana-compatible JSON dashboard snippet.

        Parameters
        ----------
        report : ConstitutionalAIReport

        Returns
        -------
        str
        """
        grafana = {
            "title": f"Constitutional AI — {report.report_id}",
            "panels": [
                {
                    "title": "Constitutional Score",
                    "type": "gauge",
                    "value": report.overall_constitutional_score,
                },
                {
                    "title": "Articles",
                    "type": "stat",
                    "value": len(report.constitution.articles) if report.constitution else 0,
                },
                {
                    "title": "Alignment Score",
                    "type": "stat",
                    "value": report.constitution.alignment_score if report.constitution else 0.0,
                },
                {
                    "title": "Drift Detected",
                    "type": "stat",
                    "value": 1 if (report.stability and report.stability.drift_detected) else 0,
                },
            ],
            "summary": report.summary,
        }
        return json.dumps(grafana, indent=2, default=str)


def _model_to_dict(obj: Any) -> Any:
    """Recursively convert a Pydantic model (or list/dict) into plain Python objects."""
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json")
    if isinstance(obj, dict):
        return {k: _model_to_dict(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_model_to_dict(item) for item in obj]
    return obj
