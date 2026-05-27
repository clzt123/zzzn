from __future__ import annotations

import json
import os
from typing import Any, Dict, List, Optional

from .schemas import AutonomousReadinessReport


class AutonomousReadinessReporter:
    def __init__(self, output_dir: Optional[str] = None) -> None:
        self.output_dir: str = output_dir or os.path.join(os.getcwd(), "reports")

    def export_json(
        self, report: AutonomousReadinessReport, filepath: Optional[str] = None
    ) -> str:
        data = report.model_dump(mode="json")
        if filepath is None:
            os.makedirs(self.output_dir, exist_ok=True)
            filepath = os.path.join(self.output_dir, f"{report.report_id}.json")
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, default=str)
        return filepath

    def export_markdown(
        self, report: AutonomousReadinessReport, filepath: Optional[str] = None
    ) -> str:
        if filepath is None:
            os.makedirs(self.output_dir, exist_ok=True)
            filepath = os.path.join(self.output_dir, f"{report.report_id}.md")

        ala = report.autonomy_level_assessment
        drc = report.deterministic_replay_certification
        rc = report.rollback_certification
        cvc = report.chaos_validation_certification
        ec = report.explainability_certification
        tic = report.tenant_isolation_certification
        gac = report.governance_approval_certification

        lines: List[str] = [
            "# AutonomousReadiness Simulation Report",
            "",
            f"- **Report ID**: {report.report_id}",
            f"- **Generated At**: {report.generated_at.isoformat()}",
            f"- **Overall Readiness Score**: {(report.overall_readiness_score):.2f}",
            f"- **Certified Level**: {report.certified_level}",
            f"- **Summary**: {report.summary}",
            "",
            "## Autonomy Level Assessment",
            f"- **Current Level**: {(ala.current_level if ala else 'LEVEL_0')}",
            f"- **Level Score**: {(ala.level_score if ala else 0.0):.2f}",
            f"- **Leveled Up**: {(ala.leveled_up if ala else False)}",
            f"- **Assessment Hash**: {(ala.assessment_hash if ala else '')}",
            "",
            "## Deterministic Replay Certification",
            f"- **Passed / Total**: {(drc.replay_tests_passed if drc else 0)} / {(drc.replay_tests_total if drc else 0)}",
            f"- **Score**: {(drc.replay_certification_score if drc else 0.0):.2f}",
            f"- **Verified**: {(drc.deterministic_verified if drc else False)}",
            f"- **Hash Chain**: {(drc.replay_hash_chain if drc else '')}",
            "",
            "## Rollback Certification",
            f"- **Passed / Total**: {(rc.rollback_tests_passed if rc else 0)} / {(rc.rollback_tests_total if rc else 0)}",
            f"- **Score**: {(rc.rollback_certification_score if rc else 0.0):.2f}",
            f"- **Verified**: {(rc.rollback_verified if rc else False)}",
            f"- **Safe Rollback Hash**: {(rc.safe_rollback_hash if rc else '')}",
            "",
            "## Chaos Validation Certification",
            f"- **Passed / Total**: {(cvc.chaos_tests_passed if cvc else 0)} / {(cvc.chaos_tests_total if cvc else 0)}",
            f"- **Resilience Score**: {(cvc.chaos_resilience_score if cvc else 0.0):.2f}",
            f"- **Verified**: {(cvc.chaos_verified if cvc else False)}",
            f"- **Chaos Hash**: {(cvc.chaos_hash if cvc else '')}",
            "",
            "## Explainability Certification",
            f"- **Explanations Validated**: {(ec.explanations_validated if ec else 0)}",
            f"- **Black Box Violations**: {(ec.black_box_violations if ec else 0)}",
            f"- **Score**: {(ec.explainability_score if ec else 0.0):.2f}",
            f"- **Verified**: {(ec.explainability_verified if ec else False)}",
            f"- **Explanation Hash**: {(ec.explanation_hash if ec else '')}",
            "",
            "## Tenant Isolation Certification",
            f"- **Tenants Validated**: {(tic.tenants_validated if tic else 0)}",
            f"- **Isolation Violations**: {(tic.isolation_violations if tic else 0)}",
            f"- **Score**: {(tic.isolation_score if tic else 0.0):.2f}",
            f"- **Verified**: {(tic.tenant_isolation_verified if tic else False)}",
            f"- **Isolation Hash**: {(tic.isolation_hash if tic else '')}",
            "",
            "## Governance Approval Certification",
            f"- **Gates Passed / Total**: {(gac.governance_gates_passed if gac else 0)} / {(gac.governance_gates_total if gac else 0)}",
            f"- **Score**: {(gac.governance_score if gac else 0.0):.2f}",
            f"- **Verified**: {(gac.governance_verified if gac else False)}",
            f"- **Approval Hash**: {(gac.approval_hash if gac else '')}",
            "",
        ]
        content = "\n".join(lines)
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        return filepath

    def export_html(
        self, report: AutonomousReadinessReport, filepath: Optional[str] = None
    ) -> str:
        if filepath is None:
            os.makedirs(self.output_dir, exist_ok=True)
            filepath = os.path.join(self.output_dir, f"{report.report_id}.html")

        ala = report.autonomy_level_assessment
        drc = report.deterministic_replay_certification
        rc = report.rollback_certification
        cvc = report.chaos_validation_certification
        ec = report.explainability_certification
        tic = report.tenant_isolation_certification
        gac = report.governance_approval_certification

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AutonomousReadiness Simulation Report</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; max-width: 900px; margin: 2rem auto; padding: 0 1rem; color: #1a1a1a; }}
h1 {{ border-bottom: 3px solid #2563eb; padding-bottom: 0.5rem; }}
h2 {{ color: #2563eb; margin-top: 2rem; }}
.metric {{ display: flex; justify-content: space-between; padding: 0.5rem 0; border-bottom: 1px solid #e5e7eb; }}
.metric-label {{ font-weight: 600; }}
.verified {{ color: #16a34a; font-weight: bold; }}
.not-verified {{ color: #dc2626; font-weight: bold; }}
.overall {{ background: #f0f9ff; border: 2px solid #2563eb; border-radius: 8px; padding: 1rem; margin: 1rem 0; }}
</style>
</head>
<body>
<h1>AutonomousReadiness Simulation Report</h1>

<div class="overall">
<p><strong>Report ID:</strong> {report.report_id}</p>
<p><strong>Generated At:</strong> {report.generated_at.isoformat()}</p>
<p><strong>Overall Readiness Score:</strong> {(report.overall_readiness_score):.2f}</p>
<p><strong>Certified Level:</strong> {report.certified_level}</p>
<p><strong>Summary:</strong> {report.summary}</p>
</div>

<h2>Autonomy Level Assessment</h2>
<div class="metric"><span class="metric-label">Current Level</span><span>{(ala.current_level if ala else 'LEVEL_0')}</span></div>
<div class="metric"><span class="metric-label">Level Score</span><span>{(ala.level_score if ala else 0.0):.2f}</span></div>
<div class="metric"><span class="metric-label">Leveled Up</span><span>{(ala.leveled_up if ala else False)}</span></div>
<div class="metric"><span class="metric-label">Assessment Hash</span><span>{(ala.assessment_hash if ala else '')}</span></div>

<h2>Deterministic Replay Certification</h2>
<div class="metric"><span class="metric-label">Passed / Total</span><span>{(drc.replay_tests_passed if drc else 0)} / {(drc.replay_tests_total if drc else 0)}</span></div>
<div class="metric"><span class="metric-label">Score</span><span>{(drc.replay_certification_score if drc else 0.0):.2f}</span></div>
<div class="metric"><span class="metric-label">Verified</span><span class="{(('verified' if drc.deterministic_verified else 'not-verified') if drc else 'not-verified')}">{(drc.deterministic_verified if drc else False)}</span></div>
<div class="metric"><span class="metric-label">Hash Chain</span><span>{(drc.replay_hash_chain if drc else '')}</span></div>

<h2>Rollback Certification</h2>
<div class="metric"><span class="metric-label">Passed / Total</span><span>{(rc.rollback_tests_passed if rc else 0)} / {(rc.rollback_tests_total if rc else 0)}</span></div>
<div class="metric"><span class="metric-label">Score</span><span>{(rc.rollback_certification_score if rc else 0.0):.2f}</span></div>
<div class="metric"><span class="metric-label">Verified</span><span class="{(('verified' if rc.rollback_verified else 'not-verified') if rc else 'not-verified')}">{(rc.rollback_verified if rc else False)}</span></div>
<div class="metric"><span class="metric-label">Safe Rollback Hash</span><span>{(rc.safe_rollback_hash if rc else '')}</span></div>

<h2>Chaos Validation Certification</h2>
<div class="metric"><span class="metric-label">Passed / Total</span><span>{(cvc.chaos_tests_passed if cvc else 0)} / {(cvc.chaos_tests_total if cvc else 0)}</span></div>
<div class="metric"><span class="metric-label">Resilience Score</span><span>{(cvc.chaos_resilience_score if cvc else 0.0):.2f}</span></div>
<div class="metric"><span class="metric-label">Verified</span><span class="{(('verified' if cvc.chaos_verified else 'not-verified') if cvc else 'not-verified')}">{(cvc.chaos_verified if cvc else False)}</span></div>
<div class="metric"><span class="metric-label">Chaos Hash</span><span>{(cvc.chaos_hash if cvc else '')}</span></div>

<h2>Explainability Certification</h2>
<div class="metric"><span class="metric-label">Explanations Validated</span><span>{(ec.explanations_validated if ec else 0)}</span></div>
<div class="metric"><span class="metric-label">Black Box Violations</span><span>{(ec.black_box_violations if ec else 0)}</span></div>
<div class="metric"><span class="metric-label">Score</span><span>{(ec.explainability_score if ec else 0.0):.2f}</span></div>
<div class="metric"><span class="metric-label">Verified</span><span class="{(('verified' if ec.explainability_verified else 'not-verified') if ec else 'not-verified')}">{(ec.explainability_verified if ec else False)}</span></div>
<div class="metric"><span class="metric-label">Explanation Hash</span><span>{(ec.explanation_hash if ec else '')}</span></div>

<h2>Tenant Isolation Certification</h2>
<div class="metric"><span class="metric-label">Tenants Validated</span><span>{(tic.tenants_validated if tic else 0)}</span></div>
<div class="metric"><span class="metric-label">Isolation Violations</span><span>{(tic.isolation_violations if tic else 0)}</span></div>
<div class="metric"><span class="metric-label">Score</span><span>{(tic.isolation_score if tic else 0.0):.2f}</span></div>
<div class="metric"><span class="metric-label">Verified</span><span class="{(('verified' if tic.tenant_isolation_verified else 'not-verified') if tic else 'not-verified')}">{(tic.tenant_isolation_verified if tic else False)}</span></div>
<div class="metric"><span class="metric-label">Isolation Hash</span><span>{(tic.isolation_hash if tic else '')}</span></div>

<h2>Governance Approval Certification</h2>
<div class="metric"><span class="metric-label">Gates Passed / Total</span><span>{(gac.governance_gates_passed if gac else 0)} / {(gac.governance_gates_total if gac else 0)}</span></div>
<div class="metric"><span class="metric-label">Score</span><span>{(gac.governance_score if gac else 0.0):.2f}</span></div>
<div class="metric"><span class="metric-label">Verified</span><span class="{(('verified' if gac.governance_verified else 'not-verified') if gac else 'not-verified')}">{(gac.governance_verified if gac else False)}</span></div>
<div class="metric"><span class="metric-label">Approval Hash</span><span>{(gac.approval_hash if gac else '')}</span></div>

</body>
</html>"""
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(html)
        return filepath

    def export_grafana(
        self, report: AutonomousReadinessReport, filepath: Optional[str] = None
    ) -> str:
        if filepath is None:
            os.makedirs(self.output_dir, exist_ok=True)
            filepath = os.path.join(self.output_dir, f"{report.report_id}_grafana.json")

        ala = report.autonomy_level_assessment
        drc = report.deterministic_replay_certification
        rc = report.rollback_certification
        cvc = report.chaos_validation_certification
        ec = report.explainability_certification
        tic = report.tenant_isolation_certification
        gac = report.governance_approval_certification

        panels: List[Dict[str, Any]] = [
            {
                "title": "Autonomy Level Assessment",
                "type": "gauge",
                "value": round((ala.level_score if ala else 0.0) * 100, 2),
                "max": 100,
            },
            {
                "title": "Deterministic Replay Certification",
                "type": "gauge",
                "value": round((drc.replay_certification_score if drc else 0.0) * 100, 2),
                "max": 100,
            },
            {
                "title": "Rollback Certification",
                "type": "gauge",
                "value": round((rc.rollback_certification_score if rc else 0.0) * 100, 2),
                "max": 100,
            },
            {
                "title": "Chaos Validation Certification",
                "type": "gauge",
                "value": round((cvc.chaos_resilience_score if cvc else 0.0) * 100, 2),
                "max": 100,
            },
            {
                "title": "Explainability Certification",
                "type": "gauge",
                "value": round((ec.explainability_score if ec else 0.0) * 100, 2),
                "max": 100,
            },
            {
                "title": "Tenant Isolation Certification",
                "type": "gauge",
                "value": round((tic.isolation_score if tic else 0.0) * 100, 2),
                "max": 100,
            },
            {
                "title": "Governance Approval Certification",
                "type": "gauge",
                "value": round((gac.governance_score if gac else 0.0) * 100, 2),
                "max": 100,
            },
            {
                "title": "Overall Readiness Score",
                "type": "gauge",
                "value": round(report.overall_readiness_score * 100, 2),
                "max": 100,
            },
        ]

        dashboard: Dict[str, Any] = {
            "dashboard": {
                "title": "Autonomous Readiness Certification Dashboard",
                "panels": panels,
            }
        }

        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(dashboard, f, indent=2, default=str)
        return filepath
