"""federation/regions/reporter — JSON and Markdown export for region orchestration reports"""

from __future__ import annotations

import json
from pathlib import Path

from federation.regions.schemas import RegionOrchestrationReport


class RegionOrchestrationReporter:
    """Exports region orchestration reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: RegionOrchestrationReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: RegionOrchestrationReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Region Orchestration Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append(f"**Overall Health:** {report.overall_health.upper()}")
        lines.append("")

        if report.regions:
            lines.append("## Regions")
            lines.append("")
            lines.append(f"| Region ID | Name | Priority | Active |")
            lines.append(f"|-----------|------|----------|--------|")
            for r in report.regions:
                lines.append(f"| {r.region_id} | {r.region_name} | {r.priority} | {r.is_active} |")
            lines.append("")

        if report.health_snapshots:
            lines.append("## Health Snapshots")
            lines.append("")
            lines.append(f"| Health ID | Region | Status | Latency (ms) | Error Rate |")
            lines.append(f"|-----------|--------|--------|-------------|------------|")
            for h in report.health_snapshots:
                lines.append(f"| {h.health_id} | {h.region_id} | {h.status} | {h.latency_ms:.1f} | {h.error_rate:.2%} |")
            lines.append("")

        if report.failover_plans:
            lines.append("## Failover Plans")
            lines.append("")
            for fp in report.failover_plans:
                lines.append(f"- **{fp.plan_id}**: {fp.source_region} -> {fp.target_region} (downtime: {fp.estimated_downtime_seconds}s)")
            lines.append("")

        if report.replays:
            lines.append("## Cross-Region Replays")
            lines.append("")
            for rp in report.replays:
                lines.append(f"- **{rp.replay_id}**: {rp.source_region} -> {rp.target_region} [{rp.replay_status}]")
            lines.append("")

        if report.routing_rules:
            lines.append("## Routing Rules")
            lines.append("")
            for rr in report.routing_rules:
                lines.append(f"- **{rr.rule_id}**: {rr.source_region} -> {rr.target_region} [{rr.rule_type}] priority={rr.priority}")
            lines.append("")

        if report.residency_policies:
            lines.append("## Data Residency Policies")
            lines.append("")
            for dp in report.residency_policies:
                lines.append(f"- **{dp.policy_id}**: region={dp.region_id}, residency_required={dp.residency_required}")
            lines.append("")

        if report.latency_routes:
            lines.append("## Latency-Aware Routes")
            lines.append("")
            for lr in report.latency_routes:
                lines.append(f"- **{lr.route_id}**: {lr.source} -> {lr.target} ({lr.current_latency_ms:.1f}ms, optimal={lr.optimal_path})")
            lines.append("")

        if report.isolation_policies:
            lines.append("## Isolation Policies")
            lines.append("")
            for ip in report.isolation_policies:
                lines.append(f"- **{ip.policy_id}**: {ip.region_id} [{ip.isolation_level}] reason: {ip.reason}")
            lines.append("")

        if report.trace_proofs:
            lines.append("## Trace Continuity Proofs")
            lines.append("")
            for tp in report.trace_proofs:
                lines.append(f"- **{tp.proof_id}**: trace={tp.trace_id}, verified={tp.continuity_verified}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
