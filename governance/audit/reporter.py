"""governance/audit/reporter — JSON and Markdown export for audit reports"""

from __future__ import annotations

import json
from pathlib import Path

from governance.audit.schemas import AuditReport


class AuditReporter:
    """Exports governance audit reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "governance/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: AuditReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: AuditReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Governance Audit Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append(f"**Total Violations:** {report.total_violations}")
        lines.append("")

        lines.append("## Rules Summary")
        lines.append("")
        lines.append(f"| Status | Count |")
        lines.append(f"|--------|-------|")
        lines.append(f"| Passed | {len(report.passed_rules)} |")
        lines.append(f"| Failed | {len(report.failed_rules)} |")
        lines.append("")

        if report.cross_layer_violations:
            lines.append("## Cross-Layer Import Violations")
            lines.append("")
            lines.append(f"| Source | Target | Rule |")
            lines.append(f"|--------|--------|------|")
            for v in report.cross_layer_violations:
                lines.append(f"| {v.source_file} | {v.target_module} | {v.violation_rule} |")
            lines.append("")

        if report.schema_violations:
            lines.append("## Schema Violations")
            lines.append("")
            lines.append(f"| File | Type | Message |")
            lines.append(f"|------|------|---------|")
            for v in report.schema_violations:
                lines.append(f"| {v.file_path} | {v.violation_type} | {v.message} |")
            lines.append("")

        if report.observability_gaps:
            lines.append("## Observability Gaps")
            lines.append("")
            lines.append(f"| File | Function | Gap Type |")
            lines.append(f"|------|----------|----------|")
            for g in report.observability_gaps:
                lines.append(f"| {g.file_path} | {g.function_name or 'N/A'} | {g.gap_type} |")
            lines.append("")

        if report.missing_rollback_docs:
            lines.append("## Missing Rollback Documentation")
            lines.append("")
            for doc in report.missing_rollback_docs:
                lines.append(f"- **{doc.module_name}**: expected at `{doc.expected_path}`")
            lines.append("")

        if report.unversioned_prompts:
            lines.append("## Unversioned Prompts")
            lines.append("")
            for p in report.unversioned_prompts:
                lines.append(f"- `{p.prompt_path}` ({p.prompt_name})")
            lines.append("")

        if report.untyped_payloads:
            lines.append("## Untyped Payloads")
            lines.append("")
            lines.append(f"| File | Function | Parameter |")
            lines.append(f"|------|----------|-----------|")
            for u in report.untyped_payloads:
                lines.append(f"| {u.file_path} | {u.function_name} | {u.parameter_name} |")
            lines.append("")

        if report.policy_drifts:
            lines.append("## Policy Drifts")
            lines.append("")
            lines.append(f"| Policy | Configured | Actual | Drift % |")
            lines.append(f"|--------|------------|--------|---------|")
            for d in report.policy_drifts:
                lines.append(f"| {d.policy_name} | {d.configured_value} | {d.actual_value} | {d.drift_pct:.1f}% |")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
