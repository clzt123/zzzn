"""operations/reliability/reporter — JSON and Markdown export for reliability reports"""

from __future__ import annotations

import json
from pathlib import Path

from operations.reliability.schemas import ReliabilityReport


class ReliabilityReporter:
    """Exports reliability reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: ReliabilityReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: ReliabilityReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Reliability Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append("")

        if report.platform_score:
            ps = report.platform_score
            lines.append("## Platform Score")
            lines.append("")
            lines.append(f"**Platform Report ID:** {ps.report_id}")
            lines.append("")
            lines.append(f"| Metric | Value |")
            lines.append(f"|--------|-------|")
            lines.append(f"| Overall Score | {ps.overall_score} |")
            lines.append(f"| SSE Stability | {ps.sse_stability} |")
            lines.append(f"| LLM Timeout Health | {ps.llm_timeout_health} |")
            lines.append(f"| Hallucination Trend | {ps.hallucination_trend_health} |")
            lines.append(f"| RCA Accuracy | {ps.rca_accuracy} |")
            lines.append(f"| Tenant Isolation | {ps.tenant_isolation_health} |")
            lines.append(f"| MES Connectivity | {ps.mes_connectivity_health} |")
            lines.append(f"| Queue Backpressure | {ps.queue_backpressure_health} |")
            lines.append(f"| Rollback Readiness | {ps.rollback_readiness} |")
            lines.append("")

            if ps.factory_scores:
                lines.append("### Factory Scores")
                lines.append("")
                lines.append(f"| Factory | Score |")
                lines.append(f"|---------|-------|")
                for f in ps.factory_scores:
                    lines.append(f"| {f.factory_id} | {f.overall_score} |")
                lines.append("")

            if ps.slo_predictions:
                lines.append("### SLO Breach Predictions")
                lines.append("")
                lines.append(f"| SLO | Current | Predicted (7d) | Breach Probability |")
                lines.append(f"|-----|---------|----------------|--------------------|")
                for p in ps.slo_predictions:
                    lines.append(
                        f"| {p.slo_name} | {p.current_value} | {p.predicted_value_7d} | {p.breach_probability:.2%} |"
                    )
                lines.append("")

        if report.sse_metrics:
            m = report.sse_metrics
            lines.append("## SSE Stability")
            lines.append("")
            lines.append(f"- **Stability Score:** {m.stability_score}")
            lines.append(f"- **Drop Rate:** {m.drop_rate:.2%}")
            lines.append(f"- **Total Connections:** {m.total_connections}")
            lines.append(f"- **Total Drops:** {m.total_drops}")
            lines.append("")

        if report.llm_timeout:
            m = report.llm_timeout
            lines.append("## LLM Timeout")
            lines.append("")
            lines.append(f"- **Health Score:** {m.latency_health_score}")
            lines.append(f"- **Timeout Rate:** {m.timeout_rate:.2%}")
            lines.append(f"- **Total Calls:** {m.total_calls}")
            lines.append(f"- **P95 Latency:** {m.p95_latency_ms}ms")
            lines.append("")

        if report.hallucination_trend:
            m = report.hallucination_trend
            lines.append("## Hallucination Trend")
            lines.append("")
            lines.append(f"- **Current Rate:** {m.current_rate:.4f}")
            lines.append(f"- **Trend:** {m.trend_direction}")
            lines.append(f"- **Data Points:** {m.data_points}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
