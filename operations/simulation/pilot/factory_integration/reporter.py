from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any

from operations.simulation.pilot.factory_integration.schemas import FactoryPilotReport


class FactoryPilotReporter:
    """Generates JSON, Markdown, and HTML reports for FactoryPilot."""

    def __init__(self, output_dir: str | None = None) -> None:
        self.output_dir: str = output_dir or os.getcwd()

    def _resolve_path(self, filename: str) -> str:
        return os.path.join(self.output_dir, filename)

    def export_json(self, report: FactoryPilotReport) -> str:
        path = self._resolve_path(f"{report.report_id}.json")
        payload = report.model_dump(mode="json")
        with open(path, "w", encoding="utf-8") as fh:
            json.dump(payload, fh, indent=2, default=str)
        return path

    def export_markdown(self, report: FactoryPilotReport) -> str:
        path = self._resolve_path(f"{report.report_id}.md")
        lines: list[str] = []
        lines.append("# FactoryPilot Simulation Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated At:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Score:** {(report.overall_pilot_score if report else 0.0):.2f}")
        lines.append("")

        if report.shadow_mode_rca:
            sr = report.shadow_mode_rca
            lines.append("## Shadow Mode RCA")
            lines.append(f"- RCA Count: {sr.shadow_rca_count}")
            lines.append(f"- Accuracy: {(sr.rca_accuracy if sr else 0.0):.4f}")
            lines.append(f"- Production Impact: {(sr.production_impact if sr else 0.0):.4f}")
            lines.append(f"- Hash: {sr.shadow_hash}")
            lines.append("")

        if report.operator_trust_metrics:
            ot = report.operator_trust_metrics
            lines.append("## Operator Trust")
            lines.append(f"- Trust Score: {(ot.trust_score if ot else 0.0):.4f}")
            lines.append(f"- Intervention Acceptance: {(ot.intervention_acceptance if ot else 0.0):.4f}")
            lines.append(f"- False Override Rate: {(ot.false_override_rate if ot else 0.0):.4f}")
            lines.append("")

        if report.mttr_improvement:
            mt = report.mttr_improvement
            lines.append("## MTTR Improvement")
            lines.append(f"- Before: {(mt.mttr_before_ms if mt else 0.0):.2f}ms")
            lines.append(f"- After: {(mt.mttr_after_ms if mt else 0.0):.2f}ms")
            lines.append(f"- Improvement: {(mt.improvement_pct if mt else 0.0):.4f}")
            lines.append("")

        if report.scrap_reduction_tracking:
            sc = report.scrap_reduction_tracking
            lines.append("## Scrap Reduction")
            lines.append(f"- Before: {(sc.scrap_rate_before if sc else 0.0):.4f}")
            lines.append(f"- After: {(sc.scrap_rate_after if sc else 0.0):.4f}")
            lines.append(f"- Reduction: {(sc.reduction_pct if sc else 0.0):.4f}")
            lines.append(f"- Tenant: {sc.tenant_id}")
            lines.append("")

        if report.hallucination_rate:
            hl = report.hallucination_rate
            lines.append("## Hallucination Rate")
            lines.append(f"- Hallucinations: {hl.hallucination_count}/{hl.total_recommendations}")
            lines.append(f"- Rate: {(hl.hallucination_rate if hl else 0.0):.4f}")
            lines.append("")

        if report.false_positive_rate:
            fp = report.false_positive_rate
            lines.append("## False Positive Rate")
            lines.append(f"- FP/TP: {fp.false_positives}/{fp.true_positives}")
            lines.append(f"- Rate: {(fp.false_positive_rate if fp else 0.0):.4f}")
            lines.append(f"- Threshold Adjusted: {fp.threshold_adjusted}")
            lines.append("")

        if report.mes_data_ingestion:
            me = report.mes_data_ingestion
            lines.append("## MES Data Ingestion")
            lines.append(f"- Streams: {me.mes_streams}")
            lines.append(f"- Ingestion Rate: {(me.ingestion_rate if me else 0.0):.2f}")
            lines.append(f"- Freshness: {(me.data_freshness_ms if me else 0.0):.2f}ms")
            lines.append("")

        if report.summary:
            lines.append(f"## Summary\n\n{report.summary}\n")

        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        return path

    def _add_replay_table(self, lines: list[str], title: str, rows: list[dict[str, Any]]) -> None:
        if not rows:
            return
        lines.append(f"<h3>{title}</h3>")
        keys = list(rows[0].keys())
        lines.append("<table border='1'>")
        lines.append("<tr>" + "".join(f"<th>{k}</th>" for k in keys) + "</tr>")
        for row in rows:
            cells = "".join(f"<td>{row[k]}</td>" for k in keys)
            lines.append(f"<tr>{cells}</tr>")
        lines.append("</table>")

    def export_html(self, report: FactoryPilotReport) -> str:
        path = self._resolve_path(f"{report.report_id}.html")
        lines: list[str] = []
        lines.append("<html><head><meta charset='utf-8'><title>FactoryPilot Simulation Report</title></head>")
        lines.append("<body>")
        lines.append("<h1>FactoryPilot Simulation Report</h1>")
        lines.append(f"<p><strong>Report ID:</strong> {report.report_id}</p>")
        lines.append(f"<p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>")
        lines.append(f"<p><strong>Overall Score:</strong> {(report.overall_pilot_score if report else 0.0):.2f}</p>")

        if report.shadow_mode_rca:
            sr = report.shadow_mode_rca
            self._add_replay_table(lines, "Shadow Mode RCA", [
                {"Field": "RCA Count", "Value": str(sr.shadow_rca_count)},
                {"Field": "Accuracy", "Value": f"{(sr.rca_accuracy if sr else 0.0):.4f}"},
                {"Field": "Production Impact", "Value": f"{(sr.production_impact if sr else 0.0):.4f}"},
                {"Field": "Hash", "Value": sr.shadow_hash},
            ])

        if report.operator_trust_metrics:
            ot = report.operator_trust_metrics
            self._add_replay_table(lines, "Operator Trust", [
                {"Field": "Trust Score", "Value": f"{(ot.trust_score if ot else 0.0):.4f}"},
                {"Field": "Acceptance", "Value": f"{(ot.intervention_acceptance if ot else 0.0):.4f}"},
                {"Field": "Override Rate", "Value": f"{(ot.false_override_rate if ot else 0.0):.4f}"},
            ])

        if report.mttr_improvement:
            mt = report.mttr_improvement
            self._add_replay_table(lines, "MTTR Improvement", [
                {"Field": "Before (ms)", "Value": f"{(mt.mttr_before_ms if mt else 0.0):.2f}"},
                {"Field": "After (ms)", "Value": f"{(mt.mttr_after_ms if mt else 0.0):.2f}"},
                {"Field": "Improvement", "Value": f"{(mt.improvement_pct if mt else 0.0):.4f}"},
            ])

        if report.scrap_reduction_tracking:
            sc = report.scrap_reduction_tracking
            self._add_replay_table(lines, "Scrap Reduction", [
                {"Field": "Before", "Value": f"{(sc.scrap_rate_before if sc else 0.0):.4f}"},
                {"Field": "After", "Value": f"{(sc.scrap_rate_after if sc else 0.0):.4f}"},
                {"Field": "Reduction", "Value": f"{(sc.reduction_pct if sc else 0.0):.4f}"},
                {"Field": "Tenant", "Value": sc.tenant_id},
            ])

        if report.hallucination_rate:
            hl = report.hallucination_rate
            self._add_replay_table(lines, "Hallucination Rate", [
                {"Field": "Count", "Value": f"{hl.hallucination_count}/{hl.total_recommendations}"},
                {"Field": "Rate", "Value": f"{(hl.hallucination_rate if hl else 0.0):.4f}"},
            ])

        if report.false_positive_rate:
            fp = report.false_positive_rate
            self._add_replay_table(lines, "False Positive Rate", [
                {"Field": "FP/TP", "Value": f"{fp.false_positives}/{fp.true_positives}"},
                {"Field": "Rate", "Value": f"{(fp.false_positive_rate if fp else 0.0):.4f}"},
                {"Field": "Threshold Adjusted", "Value": str(fp.threshold_adjusted)},
            ])

        if report.mes_data_ingestion:
            me = report.mes_data_ingestion
            self._add_replay_table(lines, "MES Data Ingestion", [
                {"Field": "Streams", "Value": str(me.mes_streams)},
                {"Field": "Rate", "Value": f"{(me.ingestion_rate if me else 0.0):.2f}"},
                {"Field": "Freshness (ms)", "Value": f"{(me.data_freshness_ms if me else 0.0):.2f}"},
            ])

        if report.summary:
            lines.append(f"<h3>Summary</h3><p>{report.summary}</p>")

        lines.append("</body></html>")

        with open(path, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines))
        return path
