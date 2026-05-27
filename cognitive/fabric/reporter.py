"""cognitive/fabric/reporter — JSON, MD, Grafana JSON export for cross-domain fabric reports"""

from __future__ import annotations

import json
from pathlib import Path

from cognitive.fabric.schemas import CrossDomainFabricReport


class CrossDomainFabricReporter:
    """Exports cross-domain fabric reports in JSON, Markdown, and Grafana JSON formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------
    # JSON
    # ------------------------------------------------------------------

    def export_json(self, report: CrossDomainFabricReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    # ------------------------------------------------------------------
    # Markdown
    # ------------------------------------------------------------------

    def export_markdown(self, report: CrossDomainFabricReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Cross-Domain Fabric Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Fabric Health:** {report.overall_fabric_health:.1f}%")
        lines.append("")

        # MES
        for m in report.mes_intelligence:
            lines.append("## MES Intelligence")
            lines.append(f"- OEE: {m.oee_pct:.1f}% | Quality Yield: {m.quality_yield_pct:.1f}%")
            lines.append(f"- Active Lines: {m.production_lines_active} | Shutdown Risk: {m.shutdown_risk_pct:.1f}%")
            if m.bottleneck_stations:
                lines.append(f"- Bottlenecks: {', '.join(m.bottleneck_stations)}")
            lines.append("")

        # RCA
        for r in report.rca_intelligence:
            lines.append("## RCA Intelligence")
            lines.append(f"- Active Investigations: {r.active_investigations} | Root Causes: {r.root_causes_identified}")
            lines.append(f"- MTTR: {r.mean_time_to_detect_min:.1f}min")
            if r.recurring_patterns:
                lines.append(f"- Recurring: {', '.join(r.recurring_patterns)}")
            lines.append("")

        # Ops
        for o in report.operational_intelligence:
            lines.append("## Operational Intelligence")
            lines.append(f"- Services: {o.healthy_services}/{o.total_services} healthy ({o.degraded_services} degraded)")
            lines.append(f"- Change Success: {o.change_success_rate:.1f}% | MTBF: {o.mtbf_hours:.1f}h | MTTR: {o.mttr_minutes:.1f}min")
            lines.append("")

        # Governance
        for g in report.governance_intelligence:
            lines.append("## Governance Intelligence")
            lines.append(f"- Policies: {g.policies_active} | Compliance: {g.compliance_pct:.1f}%")
            lines.append(f"- Open Findings: {g.audit_findings_open} | Pending Reviews: {g.pending_reviews}")
            lines.append("")

        # Reliability
        for r in report.reliability_intelligence:
            lines.append("## Reliability Intelligence")
            lines.append(f"- SLA: {r.overall_sla_pct:.1f}% | Error Budget: {r.error_budget_remaining_pct:.1f}%")
            lines.append(f"- SLO Violations: {r.slo_violations_this_month} | MTBF: {r.mean_time_between_failures_hours:.1f}h")
            lines.append("")

        # Financial
        for f in report.financial_intelligence:
            lines.append("## Financial Intelligence")
            lines.append(f"- Spend: ${f.monthly_spend:.0f} | Budget Use: {f.budget_utilization_pct:.1f}%")
            lines.append(f"- Savings: ${f.savings_identified:.0f} | Waste: {f.waste_pct:.1f}%")
            lines.append("")

        # Supply Chain
        for s in report.supply_chain_intelligence:
            lines.append("## Supply Chain Intelligence")
            lines.append(f"- Suppliers: {s.active_suppliers} | On-Time: {s.on_time_delivery_pct:.1f}%")
            lines.append(f"- Vendor Risk: {s.vendor_risk_score:.1f} | Disruption: {s.disruption_probability_pct:.1f}%")
            lines.append("")

        # Correlations
        if report.cross_domain_correlations:
            lines.append("## Cross-Domain Correlations")
            for c in report.cross_domain_correlations:
                domains = " <-> ".join(c["domains"])
                lines.append(f"- **{domains}** ({c['type']}): {c['insight']} [strength={c['strength']:.1f}]")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    # ------------------------------------------------------------------
    # Grafana JSON
    # ------------------------------------------------------------------

    def export_grafana_json(self, report: CrossDomainFabricReport) -> str:
        path = self.output_dir / f"{report.report_id}-grafana.json"

        panels: list[dict] = []

        for m in report.mes_intelligence:
            panels.append({"title": f"MES — OEE", "type": "gauge", "value": m.oee_pct, "max": 100})
            panels.append({"title": f"MES — Shutdown Risk", "type": "gauge", "value": m.shutdown_risk_pct, "max": 100})

        for o in report.operational_intelligence:
            panels.append({"title": "Ops — Change Success Rate", "type": "gauge", "value": o.change_success_rate, "max": 100})

        for g in report.governance_intelligence:
            panels.append({"title": "Governance — Compliance", "type": "gauge", "value": g.compliance_pct, "max": 100})

        for r in report.reliability_intelligence:
            panels.append({"title": "Reliability — SLA", "type": "gauge", "value": r.overall_sla_pct, "max": 100})

        for f in report.financial_intelligence:
            panels.append({"title": "Financial — Budget Use", "type": "gauge", "value": f.budget_utilization_pct, "max": 100})

        for s in report.supply_chain_intelligence:
            panels.append({"title": "Supply Chain — Disruption", "type": "gauge", "value": s.disruption_probability_pct, "max": 100})

        grafana_dashboard = {
            "dashboard": {
                "title": f"Cross-Domain Fabric — {report.report_id}",
                "panels": panels,
            }
        }
        path.write_text(json.dumps(grafana_dashboard, indent=2), encoding="utf-8")
        return str(path)
