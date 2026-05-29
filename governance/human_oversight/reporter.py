"""governance/human_oversight/reporter — JSON, Markdown, and HTML export"""

from __future__ import annotations

import json
from pathlib import Path

from governance.human_oversight.schemas import HumanOversightReport


class HumanOversightReporter:
    """Exports human oversight reports in JSON, Markdown, and HTML formats."""

    def __init__(self, output_dir: str = "governance/reports/output") -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: HumanOversightReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: HumanOversightReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# HumanOversight Simulation Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Version:** {report.__version__}")
        lines.append(f"**Overall Oversight Score:** {report.overall_oversight_score:.2f}")
        lines.append("")

        if report.human_approval_workflow:
            haw = report.human_approval_workflow
            lines.append("## Human Approval Workflow")
            lines.append("")
            lines.append(f"| Metric | Value |")
            lines.append(f"|--------|-------|")
            lines.append(f"| Workflow ID | {haw.workflow_id} |")
            lines.append(f"| Pending Approvals | {haw.pending_approvals} |")
            lines.append(f"| Approval Rate | {haw.approval_rate:.2f} |")
            lines.append(f"| Avg Latency (ms) | {haw.avg_approval_latency_ms:.2f} |")
            lines.append(f"| States | {', '.join(haw.workflow_states)} |")
            lines.append("")

        if report.operator_intervention_control:
            oic = report.operator_intervention_control
            lines.append("## Operator Intervention Control")
            lines.append("")
            lines.append(f"| Metric | Value |")
            lines.append(f"|--------|-------|")
            lines.append(f"| Intervention ID | {oic.intervention_id} |")
            lines.append(f"| Interventions Triggered | {oic.interventions_triggered} |")
            lines.append(f"| Acceptance Rate | {oic.intervention_acceptance_rate:.2f} |")
            lines.append(f"| Lineage Hash | {oic.intervention_lineage_hash} |")
            lines.append("")

        if report.governance_escalation_routing:
            ger = report.governance_escalation_routing
            lines.append("## Governance Escalation Routing")
            lines.append("")
            lines.append(f"| Metric | Value |")
            lines.append(f"|--------|-------|")
            lines.append(f"| Escalation ID | {ger.escalation_id} |")
            lines.append(f"| Levels | {', '.join(ger.escalation_levels)} |")
            lines.append(f"| Escalation Count | {ger.escalation_count} |")
            lines.append(f"| Routing Accuracy | {ger.routing_accuracy:.2f} |")
            lines.append("")

        if report.explainability_snapshot:
            es = report.explainability_snapshot
            lines.append("## Explainability Snapshot")
            lines.append("")
            lines.append(f"| Metric | Value |")
            lines.append(f"|--------|-------|")
            lines.append(f"| Snapshot ID | {es.snapshot_id} |")
            lines.append(f"| Explanation Depth | {es.explanation_depth} |")
            lines.append(f"| Explainability Score | {es.explainability_score:.2f} |")
            lines.append(f"| Decision Factors | {', '.join(es.decision_factors)} |")
            lines.append(f"| Timestamp | {es.snapshot_timestamp.isoformat()} |")
            lines.append("")

        if report.executive_override_mechanism:
            eom = report.executive_override_mechanism
            lines.append("## Executive Override Mechanism")
            lines.append("")
            lines.append(f"| Metric | Value |")
            lines.append(f"|--------|-------|")
            lines.append(f"| Override ID | {eom.override_id} |")
            lines.append(f"| Overrides Available | {eom.overrides_available} |")
            lines.append(f"| Overrides Executed | {eom.overrides_executed} |")
            lines.append(f"| Approval Required | {eom.executive_approval_required} |")
            lines.append(f"| Audit Hash | {eom.override_audit_hash} |")
            lines.append("")

        if report.decision_audit_trail:
            dat = report.decision_audit_trail
            lines.append("## Decision Audit Trail")
            lines.append("")
            lines.append(f"| Metric | Value |")
            lines.append(f"|--------|-------|")
            lines.append(f"| Trail ID | {dat.trail_id} |")
            lines.append(f"| Audit Entries | {dat.audit_entries} |")
            lines.append(f"| Audit Completeness | {dat.audit_completeness:.2f} |")
            lines.append(f"| Auditor Verifications | {dat.auditor_verifications} |")
            lines.append(f"| Immutable Trail | {dat.immutable_trail} |")
            lines.append(f"| Trail Hash Chain | {dat.trail_hash_chain} |")
            lines.append("")

        if report.enterprise_governance_human_in_loop_gate:
            shg = report.enterprise_governance_human_in_loop_gate
            lines.append("## Enterprise Governance Human-In-Loop Gate")
            lines.append("")
            lines.append(f"| Metric | Value |")
            lines.append(f"|--------|-------|")
            lines.append(f"| Gate ID | {shg.gate_id} |")
            lines.append(f"| Checks Passed | {shg.gate_checks_passed} |")
            lines.append(f"| Checks Failed | {shg.gate_checks_failed} |")
            lines.append(f"| Human Override Required | {shg.human_override_required} |")
            lines.append(f"| Gate Decisions | {', '.join(shg.gate_decisions)} |")
            lines.append(f"| Enterprise Governance Hash | {shg.enterprise_governance_hash} |")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: HumanOversightReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.html"

        content = self._generate_html(report)
        path.write_text(content, encoding="utf-8")
        return str(path)

    def _generate_html(self, report: HumanOversightReport) -> str:
        css = """
        <style>
            body { font-family: 'Segoe UI', system-ui, sans-serif; margin: 20px; color: #1e1e1e; background: #f5f5f5; }
            .container { max-width: 1000px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,0.1); }
            h1 { color: #0078d4; border-bottom: 2px solid #0078d4; padding-bottom: 10px; }
            h2 { color: #333; margin-top: 30px; border-bottom: 1px solid #ddd; padding-bottom: 5px; }
            table { border-collapse: collapse; width: 100%; margin: 10px 0; }
            th { background: #0078d4; color: white; padding: 8px 12px; text-align: left; }
            td { padding: 8px 12px; border-bottom: 1px solid #eee; }
            tr:nth-child(even) { background: #f9f9f9; }
            .score { font-size: 1.2em; font-weight: bold; color: #0078d4; }
            .summary { background: #e8f4fd; padding: 15px; border-radius: 5px; margin-top: 20px; }
            .badge { display: inline-block; padding: 2px 8px; border-radius: 12px; font-size: 0.8em; color: white; }
            .badge-pass { background: #107c10; }
            .badge-warn { background: #ff8c00; }
        </style>
        """

        sections = []
        sections.append(f"<h1>HumanOversight Simulation Report</h1>")
        sections.append(f"<p><strong>Report ID:</strong> {report.report_id}</p>")
        sections.append(f"<p><strong>Generated:</strong> {report.generated_at.isoformat()}</p>")
        sections.append(f"<p><strong>Version:</strong> {report.__version__}</p>")
        sections.append(f"<p class='score'>Overall Oversight Score: {(report.overall_oversight_score if report else 0.0):.2f}</p>")

        sections.append(self._add_replay_table(report))

        if report.summary:
            sections.append(f"<div class='summary'><strong>Summary:</strong> {report.summary}</div>")

        return f"<!DOCTYPE html><html><head><meta charset='utf-8'><title>HumanOversight Report</title>{css}</head><body><div class='container'>{' '.join(sections)}</div></body></html>"

    def _add_replay_table(self, report: HumanOversightReport) -> str:
        rows = []

        def add_row(label: str, value: str) -> None:
            rows.append(f"<tr><td>{label}</td><td>{value}</td></tr>")

        if report.human_approval_workflow:
            haw = report.human_approval_workflow
            add_row("Approval Workflow ID", haw.workflow_id)
            add_row("Pending Approvals", str(haw.pending_approvals))
            add_row("Approval Rate", f"{(haw.approval_rate if haw else 0.0):.2f}")
            add_row("Avg Latency (ms)", f"{(haw.avg_approval_latency_ms if haw else 0.0):.2f}")

        if report.operator_intervention_control:
            oic = report.operator_intervention_control
            add_row("Intervention ID", oic.intervention_id)
            add_row("Interventions Triggered", str(oic.interventions_triggered))
            add_row("Intervention Acceptance Rate", f"{(oic.intervention_acceptance_rate if oic else 0.0):.2f}")
            add_row("Lineage Hash", oic.intervention_lineage_hash[:16] + "...")

        if report.governance_escalation_routing:
            ger = report.governance_escalation_routing
            add_row("Escalation ID", ger.escalation_id)
            add_row("Escalation Count", str(ger.escalation_count))
            add_row("Routing Accuracy", f"{(ger.routing_accuracy if ger else 0.0):.2f}")

        if report.explainability_snapshot:
            es_snap = report.explainability_snapshot
            add_row("Snapshot ID", es_snap.snapshot_id)
            add_row("Explanation Depth", str(es_snap.explanation_depth))
            add_row("Explainability Score", f"{(es_snap.explainability_score if es_snap else 0.0):.2f}")

        if report.executive_override_mechanism:
            eom = report.executive_override_mechanism
            add_row("Override ID", eom.override_id)
            add_row("Overrides Available", str(eom.overrides_available))
            add_row("Overrides Executed", str(eom.overrides_executed))
            add_row("Approval Required", str(eom.executive_approval_required))

        if report.decision_audit_trail:
            dat = report.decision_audit_trail
            add_row("Trail ID", dat.trail_id)
            add_row("Audit Entries", str(dat.audit_entries))
            add_row("Audit Completeness", f"{(dat.audit_completeness if dat else 0.0):.2f}")
            add_row("Immutable", str(dat.immutable_trail))

        if report.enterprise_governance_human_in_loop_gate:
            shg = report.enterprise_governance_human_in_loop_gate
            add_row("Gate ID", shg.gate_id)
            add_row("Checks Passed", str(shg.gate_checks_passed))
            add_row("Checks Failed", str(shg.gate_checks_failed))
            add_row("Override Required", str(shg.human_override_required))

        if not rows:
            return "<p>No data available.</p>"

        table = "<table><thead><tr><th>Metric</th><th>Value</th></tr></thead><tbody>"
        table += "".join(rows)
        table += "</tbody></table>"
        return table
