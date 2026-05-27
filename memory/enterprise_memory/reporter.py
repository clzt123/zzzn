"""memory/enterprise_memory/reporter — enterprise memory reporter"""

from __future__ import annotations

import json
from pathlib import Path

from .schemas import EnterpriseMemoryReport


class EnterpriseMemoryReporter:
    """Exports enterprise memory reports in JSON, Markdown, HTML, and Grafana formats."""

    def __init__(self, output_dir: str) -> None:
        self.output_dir = Path(output_dir)

    def export_json(self, report: EnterpriseMemoryReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.json"
        dumped = json.dumps(report.model_dump(mode="json"), indent=2)
        path.write_text(dumped, encoding="utf-8")
        return str(path)

    def export_markdown(self, report: EnterpriseMemoryReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.md"

        lines: list[str] = []
        lines.append(f"# Enterprise Memory Report: {report.report_id}")
        lines.append("")
        lines.append(f"**Generated:** {report.generated_at.isoformat()}")
        lines.append(f"**Overall Memory Score:** {report.overall_memory_score:.4f}")
        lines.append("")

        if report.knowledge_continuum:
            kc = report.knowledge_continuum
            lines.append("## Knowledge Continuum")
            lines.append("")
            lines.append(f"- **Segment ID:** {kc.segment_id}")
            lines.append(f"- **Domain:** {kc.knowledge_domain}")
            lines.append(f"- **Coverage:** {kc.segment_coverage:.4f}")
            lines.append(f"- **Period:** {kc.time_period_start} to {kc.time_period_end}")
            if kc.key_insights:
                lines.append("- **Key Insights:**")
                for ins in kc.key_insights:
                    lines.append(f"  - {ins}")
            lines.append(f"- **Hash:** {kc.segment_hash}")
            lines.append("")

        if report.causal_memory:
            cm = report.causal_memory
            lines.append("## RCA Causal Memory")
            lines.append("")
            lines.append(f"- **Node ID:** {cm.node_id}")
            lines.append(f"- **Root Cause:** {cm.root_cause}")
            lines.append(f"- **Causal Strength:** {cm.causal_strength:.4f}")
            lines.append(f"- **Memory Retention:** {cm.memory_retention:.4f}")
            if cm.causal_links:
                lines.append("- **Causal Links:**")
                for link in cm.causal_links:
                    lines.append(f"  - {link}")
            if cm.related_incidents:
                lines.append("- **Related Incidents:**")
                for inc in cm.related_incidents:
                    lines.append(f"  - {inc}")
            lines.append(f"- **Hash:** {cm.node_hash}")
            lines.append("")

        if report.operator_experience:
            oe = report.operator_experience
            lines.append("## Operator Experience")
            lines.append("")
            lines.append(f"- **Artifact ID:** {oe.artifact_id}")
            lines.append(f"- **Operator:** {oe.operator_id}")
            lines.append(f"- **Domain:** {oe.skill_domain}")
            lines.append(f"- **Experience Level:** {oe.experience_level:.4f}")
            if oe.lessons_learned:
                lines.append("- **Lessons Learned:**")
                for lesson in oe.lessons_learned:
                    lines.append(f"  - {lesson}")
            lines.append(f"- **Hash:** {oe.artifact_hash}")
            lines.append("")

        if report.governance_lineage:
            gl = report.governance_lineage
            lines.append("## Governance Lineage")
            lines.append("")
            lines.append(f"- **Record ID:** {gl.record_id}")
            lines.append(f"- **Policy:** {gl.policy_name}")
            lines.append(f"- **Fidelity:** {gl.governance_fidelity:.4f}")
            if gl.policy_versions:
                lines.append("- **Versions:**")
                for v in gl.policy_versions:
                    lines.append(f"  - {v}")
            if gl.decision_timeline:
                lines.append("- **Decision Timeline:**")
                for dt in gl.decision_timeline:
                    lines.append(f"  - {dt}")
            lines.append(f"- **Hash:** {gl.lineage_hash}")
            lines.append("")

        if report.strategic_trace:
            st = report.strategic_trace
            lines.append("## Strategic Decision Trace")
            lines.append("")
            lines.append(f"- **Trace ID:** {st.trace_id}")
            lines.append(f"- **Decision:** {st.decision_description}")
            lines.append(f"- **Context:** {st.decision_context}")
            lines.append(f"- **Outcome:** {st.outcome_observed}")
            lines.append(f"- **Quality:** {st.decision_quality:.4f}")
            lines.append(f"- **Hash:** {st.trace_hash}")
            lines.append("")

        if report.memory_retrieval:
            mr = report.memory_retrieval
            lines.append("## Memory Retrieval")
            lines.append("")
            lines.append(f"- **Query ID:** {mr.query_id}")
            lines.append(f"- **Query:** {mr.query_text}")
            lines.append(f"- **Precision:** {mr.retrieval_precision:.4f}")
            lines.append(f"- **Latency:** {mr.retrieval_latency:.4f}s")
            if mr.retrieved_segments:
                lines.append("- **Retrieved Segments:**")
                for seg in mr.retrieved_segments:
                    lines.append(f"  - {seg}")
            lines.append(f"- **Hash:** {mr.query_hash}")
            lines.append("")

        if report.memory_consolidation:
            mc = report.memory_consolidation
            lines.append("## Memory Consolidation")
            lines.append("")
            lines.append(f"- **Consolidation ID:** {mc.consolidation_id}")
            lines.append(f"- **Segments:** {mc.segments_consolidated}")
            lines.append(f"- **Strategy:** {mc.consolidation_strategy}")
            lines.append(f"- **Compression Ratio:** {mc.knowledge_compression_ratio:.4f}")
            lines.append(f"- **Hash:** {mc.consolidation_hash}")
            lines.append("")

        if report.summary:
            lines.append("## Summary")
            lines.append("")
            lines.append(report.summary)
            lines.append("")

        path.write_text("\n".join(lines), encoding="utf-8")
        return str(path)

    def export_html(self, report: EnterpriseMemoryReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}.html"

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Enterprise Memory Report: {report.report_id}</title>
<style>
body {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif; max-width: 1000px; margin: 0 auto; padding: 2rem; color: #1a1a1a; background: #f9fafb; }}
h1 {{ border-bottom: 3px solid #7c3aed; padding-bottom: 0.5rem; color: #6d28d9; }}
h2 {{ color: #7c3aed; margin-top: 2rem; border-bottom: 1px solid #e5e7eb; padding-bottom: 0.25rem; }}
.score-badge {{ display: inline-block; background: #7c3aed; color: white; padding: 0.5rem 1.5rem; border-radius: 2rem; font-size: 1.5rem; font-weight: bold; margin: 1rem 0; }}
.section-card {{ background: white; border-radius: 0.5rem; padding: 1.5rem; margin: 1rem 0; box-shadow: 0 1px 3px rgba(0,0,0,0.1); }}
.hash {{ font-family: monospace; font-size: 0.8rem; color: #6b7280; word-break: break-all; }}
table {{ border-collapse: collapse; width: 100%; margin: 1rem 0; }}
th, td {{ text-align: left; padding: 8px 12px; border-bottom: 1px solid #e5e7eb; }}
th {{ background: #f3f4f6; font-weight: 600; }}
</style>
</head>
<body>
<h1>Enterprise Memory Report: {report.report_id}</h1>
<p>Generated: {report.generated_at.isoformat()} | Version: {report.__version__}</p>
<div class="score-badge">Overall Score: {(report.overall_memory_score if report else 0.0):.2f}</div>
"""

        if report.knowledge_continuum:
            kc = report.knowledge_continuum
            html += f"""
<div class="section-card">
<h2>Knowledge Continuum</h2>
<p><strong>Domain:</strong> {kc.knowledge_domain}</p>
<p><strong>Coverage:</strong> {(kc.segment_coverage if kc else 0.0):.2f}</p>
<p><strong>Segment:</strong> {kc.segment_id}</p>
<p class="hash">Hash: {kc.segment_hash}</p>
</div>"""

        if report.causal_memory:
            cm = report.causal_memory
            html += f"""
<div class="section-card">
<h2>RCA Causal Memory</h2>
<p><strong>Root Cause:</strong> {cm.root_cause}</p>
<p><strong>Causal Strength:</strong> {(cm.causal_strength if cm else 0.0):.2f}</p>
<p><strong>Memory Retention:</strong> {(cm.memory_retention if cm else 0.0):.2f}</p>
<p class="hash">Hash: {cm.node_hash}</p>
</div>"""

        if report.operator_experience:
            oe = report.operator_experience
            html += f"""
<div class="section-card">
<h2>Operator Experience</h2>
<p><strong>Operator:</strong> {oe.operator_id}</p>
<p><strong>Domain:</strong> {oe.skill_domain}</p>
<p><strong>Experience Level:</strong> {(oe.experience_level if oe else 0.0):.2f}</p>
<p class="hash">Hash: {oe.artifact_hash}</p>
</div>"""

        if report.governance_lineage:
            gl = report.governance_lineage
            html += f"""
<div class="section-card">
<h2>Governance Lineage</h2>
<p><strong>Policy:</strong> {gl.policy_name}</p>
<p><strong>Fidelity:</strong> {(gl.governance_fidelity if gl else 0.0):.2f}</p>
<p class="hash">Hash: {gl.lineage_hash}</p>
</div>"""

        if report.strategic_trace:
            st = report.strategic_trace
            html += f"""
<div class="section-card">
<h2>Strategic Decision Trace</h2>
<p><strong>Decision:</strong> {st.decision_description}</p>
<p><strong>Quality:</strong> {(st.decision_quality if st else 0.0):.2f}</p>
<p><strong>Outcome:</strong> {st.outcome_observed}</p>
<p class="hash">Hash: {st.trace_hash}</p>
</div>"""

        if report.memory_retrieval:
            mr = report.memory_retrieval
            html += f"""
<div class="section-card">
<h2>Memory Retrieval</h2>
<p><strong>Query:</strong> {mr.query_text}</p>
<p><strong>Precision:</strong> {(mr.retrieval_precision if mr else 0.0):.2f}</p>
<p><strong>Latency:</strong> {(mr.retrieval_latency if mr else 0.0):.4f}s</p>
<p class="hash">Hash: {mr.query_hash}</p>
</div>"""

        if report.memory_consolidation:
            mc = report.memory_consolidation
            html += f"""
<div class="section-card">
<h2>Memory Consolidation</h2>
<p><strong>Segments:</strong> {mc.segments_consolidated}</p>
<p><strong>Strategy:</strong> {mc.consolidation_strategy}</p>
<p><strong>Compression Ratio:</strong> {(mc.knowledge_compression_ratio if mc else 0.0):.4f}</p>
<p class="hash">Hash: {mc.consolidation_hash}</p>
</div>"""

        if report.summary:
            html += f"<h2>Summary</h2><p>{report.summary}</p>"

        html += """
</body>
</html>"""

        path.write_text(html, encoding="utf-8")
        return str(path)

    def export_grafana(self, report: EnterpriseMemoryReport) -> str:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        path = self.output_dir / f"{report.report_id}_grafana.json"

        panels = [
            {
                "title": "Overall Memory Score",
                "type": "gauge",
                "value": round(report.overall_memory_score * 100, 1),
                "max": 100,
            }
        ]

        if report.knowledge_continuum:
            panels.append({
                "title": "Knowledge Coverage",
                "type": "gauge",
                "value": round(report.knowledge_continuum.segment_coverage * 100, 1),
                "max": 100,
            })

        if report.causal_memory:
            panels.append({
                "title": "Memory Retention",
                "type": "gauge",
                "value": round(report.causal_memory.memory_retention * 100, 1),
                "max": 100,
            })

        if report.operator_experience:
            panels.append({
                "title": "Experience Level",
                "type": "gauge",
                "value": round(report.operator_experience.experience_level * 100, 1),
                "max": 100,
            })

        if report.governance_lineage:
            panels.append({
                "title": "Governance Fidelity",
                "type": "gauge",
                "value": round(report.governance_lineage.governance_fidelity * 100, 1),
                "max": 100,
            })

        if report.strategic_trace:
            panels.append({
                "title": "Decision Quality",
                "type": "gauge",
                "value": round(report.strategic_trace.decision_quality * 100, 1),
                "max": 100,
            })

        if report.memory_retrieval:
            panels.append({
                "title": "Retrieval Precision",
                "type": "gauge",
                "value": round(report.memory_retrieval.retrieval_precision * 100, 1),
                "max": 100,
            })

        if report.memory_consolidation:
            panels.append({
                "title": "Compression Ratio",
                "type": "gauge",
                "value": round(report.memory_consolidation.knowledge_compression_ratio * 100, 1),
                "max": 100,
            })

        grafana = {
            "dashboard": {
                "title": f"Enterprise Memory - {report.report_id}",
                "panels": panels,
            }
        }

        path.write_text(json.dumps(grafana, indent=2), encoding="utf-8")
        return str(path)
