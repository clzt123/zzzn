"""federation/knowledge/reporter — JSON + MD export for knowledge federation"""

from __future__ import annotations

import json
from pathlib import Path

from federation.knowledge.schemas import KnowledgeFederationReport


class KnowledgeFederationReporter:
    """Exports knowledge federation reports in JSON and Markdown formats."""

    def __init__(self, output_dir: str = "operations/reports/output") -> None:
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def export_json(self, report: KnowledgeFederationReport) -> str:
        path = self.output_dir / f"{report.report_id}.json"
        path.write_text(report.model_dump_json(indent=2), encoding="utf-8")
        return str(path)

    def export_markdown(self, report: KnowledgeFederationReport) -> str:
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Knowledge Federation Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Health:** {report.overall_health.upper()}")
        lines.append("")

        if report.confidence_distribution:
            cd = report.confidence_distribution
            lines.append("## Confidence Distribution")
            lines.append(f"- Mean: {cd.mean_confidence:.4f}")
            lines.append(f"- Median: {cd.median_confidence:.4f}")
            lines.append(f"- Range: [{cd.min_confidence:.4f}, {cd.max_confidence:.4f}]")
            lines.append(f"- Samples: {cd.sample_count}")
            lines.append("")

        if report.patterns:
            lines.append("## Cross-Factory Patterns")
            for p in report.patterns:
                lines.append(f"- [{p.severity.upper()}] **{p.pattern_name}**: {len(p.affected_factories)} factories, {len(p.affected_regions)} regions (corr={p.correlation_score:.2f})")
            lines.append("")

        if report.rca_correlations:
            lines.append("## RCA Correlations")
            for c in report.rca_correlations:
                lines.append(f"- {c.primary_rca_id}: {len(c.correlated_rca_ids)} correlated (strength={c.correlation_strength:.2f}, cross_region={c.cross_region})")
            lines.append("")

        if report.defect_intelligence:
            lines.append("## Shared Defect Intelligence")
            for d in report.defect_intelligence:
                lines.append(f"- [{d.defect_category}] {d.defect_signature} (region={d.source_region}, tenants={d.affected_tenant_count})")
            lines.append("")

        if report.embedding_federations:
            lines.append("## Embedding Federations")
            for e in report.embedding_federations:
                lines.append(f"- dim={e.embedding_dimension}, regions={e.participant_regions}, method={e.aggregation_method}, divergence={e.divergence_score:.4f}")
            lines.append("")

        if report.exchanges:
            lines.append("## Policy-Filtered Exchanges")
            for ex in report.exchanges:
                status = "ALLOWED" if ex.allowed else "DENIED"
                lines.append(f"- [{status}] {ex.source_region} -> {ex.target_region}: {len(ex.insight_ids)} insights")
            lines.append("")

        if report.tenant_aggregations:
            lines.append("## Tenant Aggregations")
            for ta in report.tenant_aggregations:
                safe = "SAFE" if ta.safe_to_publish else "UNSAFE"
                lines.append(f"- [{safe}] {ta.metric_name}: {ta.tenant_count} tenants (privacy_risk={ta.privacy_risk_score:.4f})")
            lines.append("")

        if report.conflict_resolutions:
            lines.append("## Conflict Resolutions")
            for cr in report.conflict_resolutions:
                lines.append(f"- [{cr.conflict_type}] {cr.region_a} vs {cr.region_b}: {cr.conflicting_entity} -> {cr.resolved_value} ({cr.resolution_strategy}, conf={cr.resolution_confidence:.4f})")
            lines.append("")

        if report.summary:
            lines.append(f"## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)
