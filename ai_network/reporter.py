"""ai_network/reporter — JSON + MD export for AI capability network"""

from __future__ import annotations

import json
from pathlib import Path

from ai_network.schemas import AICapabilityNetworkReport


class AICapabilityNetworkReporter:
    """Exports AI capability network reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: AICapabilityNetworkReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: AICapabilityNetworkReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# AI Capability Network Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Network Health:** {report.network_health.upper()}")
        lines.append("")

        if report.routes:
            lines.append("## Model Routes")
            for r in report.routes:
                active = "[ACTIVE]" if r.active else "[INACTIVE]"
                lines.append(f"- {active} {r.vendor}/{r.model_name}: {r.capability} (pri={r.priority}, ${r.cost_per_1k_tokens}/1k, {r.avg_latency_ms}ms)")
            lines.append("")

        if report.vendor_configs:
            lines.append("## Vendor Federation Configs")
            for vc in report.vendor_configs:
                lines.append(f"- Primary: {vc.primary_vendor} | Fallback: {vc.fallback_order} | Strategy: {vc.load_balance_strategy}")
            lines.append("")

        if report.selections:
            lines.append("## Adaptive Model Selections")
            for sel in report.selections:
                lines.append(f"- [{sel.workload_type}] {sel.selected_vendor}/{sel.selected_model} (conf={sel.confidence:.2f})")
            lines.append("")

        if report.regional_fallbacks:
            lines.append("## Regional Inference Fallbacks")
            for fb in report.regional_fallbacks:
                lines.append(f"- {fb.primary_region} ({fb.primary_vendor}) -> {fb.fallback_region} ({fb.fallback_vendor}) [auto={fb.auto_failover}]")
            lines.append("")

        if report.orchestrations:
            lines.append("## Capability Orchestrations")
            for co in report.orchestrations:
                lines.append(f"- {co.required_capability}: {co.selected_vendor} ({co.selection_reason})")
            lines.append("")

        if report.isolations:
            lines.append("## Vendor Isolations")
            for iso in report.isolations:
                if iso.isolation_level != "none":
                    lines.append(f"- [{iso.isolation_level.upper()}] {iso.vendor}: {iso.reason}")
            lines.append("")

        if report.summary:
            lines.append(f"## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
