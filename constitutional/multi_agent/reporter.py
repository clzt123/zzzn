"""MultiAgentGovernanceReporter — exports multi-agent governance reports in multiple formats."""
from __future__ import annotations

import json
from typing import Any

from constitutional.multi_agent.schemas import MultiAgentGovernanceReport


class MultiAgentGovernanceReporter:
    """Exports MultiAgentGovernanceReport objects in JSON, Markdown, HTML, and Grafana JSON."""

    def __init__(self, output_dir: str = "") -> None:
        self.output_dir: str = output_dir

    def export_json(self, report: MultiAgentGovernanceReport, indent: int = 2) -> str:
        """Export the report as a JSON string.

        Parameters
        ----------
        report : MultiAgentGovernanceReport
        indent : int

        Returns
        -------
        str
        """
        return json.dumps(_model_to_dict(report), indent=indent, default=str)

    def export_markdown(self, report: MultiAgentGovernanceReport) -> str:
        """Export the report as a Markdown string.

        Parameters
        ----------
        report : MultiAgentGovernanceReport

        Returns
        -------
        str
        """
        lines: list[str] = []
        lines.append("# Multi-Agent Governance Report")
        lines.append("")
        lines.append(f"**Report ID:** {report.report_id}")
        lines.append(f"**Generated At:** {report.generated_at}")
        lines.append(f"**Overall Score:** {report.overall_multi_agent_score}")
        lines.append("")
        lines.append("## Summary")
        lines.append("")
        lines.append(report.summary)
        lines.append("")

        # Coordination
        if report.coordination:
            lines.append("## Multi-Agent Coordination")
            lines.append("")
            lines.append(f"- **ID:** {report.coordination.coordination_id}")
            lines.append(f"- **Protocol:** {report.coordination.coordination_protocol}")
            lines.append(f"- **Consensus Threshold:** {report.coordination.consensus_threshold}")
            lines.append(f"- **Current Consensus:** {report.coordination.current_consensus_level}")
            lines.append(f"- **Voting Round:** {report.coordination.voting_round}")
            lines.append(f"- **Deadlock Detected:** {report.coordination.deadlock_detected}")
            lines.append(f"- **Effectiveness:** {report.coordination.coordination_effectiveness}")
            lines.append("")

        # Negotiation
        if report.negotiation:
            lines.append("## Agent Negotiation")
            lines.append("")
            lines.append(f"- **ID:** {report.negotiation.negotiation_id}")
            lines.append(f"- **Initiator:** {report.negotiation.initiating_agent}")
            lines.append(f"- **Target:** {report.negotiation.target_agent}")
            lines.append(f"- **Proposal:** {report.negotiation.proposal_summary}")
            lines.append(f"- **Accepted:** {report.negotiation.accepted}")
            lines.append(f"- **Rounds:** {report.negotiation.negotiation_rounds}")
            lines.append(f"- **Compromise Score:** {report.negotiation.compromise_score}")
            lines.append("")

        # Arbitration
        if report.arbitration:
            lines.append("## Conflict Arbitration")
            lines.append("")
            lines.append(f"- **ID:** {report.arbitration.arbitration_id}")
            lines.append(f"- **Conflict Type:** {report.arbitration.conflict_type}")
            lines.append(f"- **Rule Applied:** {report.arbitration.arbitration_rule_applied}")
            lines.append(f"- **Resolution Accepted:** {report.arbitration.resolution_accepted}")
            lines.append(f"- **Appeals:** {report.arbitration.appeal_count}")
            lines.append(f"- **Confidence:** {report.arbitration.arbitration_confidence}")
            lines.append("")

        # Inheritance Network
        if report.inheritance_network:
            lines.append("## Constitutional Inheritance Network")
            lines.append("")
            lines.append(f"- **ID:** {report.inheritance_network.network_id}")
            lines.append(f"- **Root Constitution:** {report.inheritance_network.root_constitution_id}")
            lines.append(f"- **Inheritance Depth:** {report.inheritance_network.inheritance_depth}")
            lines.append(f"- **Propagation:** {report.inheritance_network.amendment_propagation_status}")
            lines.append(f"- **Forks:** {report.inheritance_network.fork_count}")
            lines.append(f"- **Merges:** {report.inheritance_network.merge_count}")
            lines.append(f"- **Coherence:** {report.inheritance_network.network_coherence}")
            lines.append("")

        # Consistency
        if report.consistency:
            lines.append("## Governance Consistency")
            lines.append("")
            lines.append(f"- **ID:** {report.consistency.consistency_id}")
            lines.append(f"- **Consistency Score:** {report.consistency.consistency_score}")
            lines.append(f"- **Violations:** {report.consistency.violation_count}")
            lines.append(f"- **Verification Method:** {report.consistency.verification_method}")
            lines.append(f"- **Audit Trail Complete:** {report.consistency.audit_trail_complete}")
            lines.append("")

        # Sovereignty
        if report.sovereignty:
            lines.append("## Agent Sovereignty Boundary")
            lines.append("")
            lines.append(f"- **ID:** {report.sovereignty.boundary_id}")
            lines.append(f"- **Agent:** {report.sovereignty.agent_identifier}")
            lines.append(f"- **Domain:** {report.sovereignty.sovereignty_domain}")
            lines.append(f"- **Intrusion Detected:** {report.sovereignty.intrusion_detected}")
            lines.append(f"- **Violations:** {report.sovereignty.sovereignty_violation_count}")
            lines.append(f"- **Enforcement Level:** {report.sovereignty.boundary_enforcement_level}")
            lines.append("")

        # Decision Trace
        if report.decision_trace:
            lines.append("## Collective Decision Trace")
            lines.append("")
            lines.append(f"- **ID:** {report.decision_trace.trace_id}")
            lines.append(f"- **Topic:** {report.decision_trace.decision_topic}")
            lines.append(f"- **Votes For:** {report.decision_trace.votes_for}")
            lines.append(f"- **Votes Against:** {report.decision_trace.votes_against}")
            lines.append(f"- **Abstentions:** {report.decision_trace.abstentions}")
            lines.append(f"- **Rationale:** {report.decision_trace.decision_rationale}")
            lines.append(f"- **Timestamp:** {report.decision_trace.decision_timestamp}")
            lines.append("")

        return "\n".join(lines)

    def export_html(self, report: MultiAgentGovernanceReport) -> str:
        """Export the report as an HTML string.

        Parameters
        ----------
        report : MultiAgentGovernanceReport

        Returns
        -------
        str
        """
        md = self.export_markdown(report)
        html: str = (
            "<html><head><meta charset='utf-8'>"
            "<title>Multi-Agent Governance Report</title>"
            "<style>body{font-family:sans-serif;max-width:800px;margin:0 auto;padding:2em;}</style>"
            "</head><body>"
        )
        html += "<pre>" + md + "</pre>"
        html += "</body></html>"
        return html

    def export_grafana(self, report: MultiAgentGovernanceReport) -> str:
        """Export the report as a Grafana-compatible JSON dashboard.

        Parameters
        ----------
        report : MultiAgentGovernanceReport

        Returns
        -------
        str
        """
        dashboard = {
            "dashboard": {
                "title": f"Multi-Agent Governance — {report.report_id}",
                "panels": [
                    {
                        "title": "Overall Multi-Agent Score",
                        "type": "gauge",
                        "value": report.overall_multi_agent_score,
                        "max": 100,
                    },
                    {
                        "title": "Coordination Effectiveness",
                        "type": "gauge",
                        "value": (report.coordination.coordination_effectiveness if report.coordination else 0.0),
                        "max": 100,
                    },
                    {
                        "title": "Compromise Score",
                        "type": "gauge",
                        "value": (report.negotiation.compromise_score if report.negotiation else 0.0),
                        "max": 100,
                    },
                    {
                        "title": "Arbitration Confidence",
                        "type": "gauge",
                        "value": (report.arbitration.arbitration_confidence if report.arbitration else 0.0),
                        "max": 100,
                    },
                    {
                        "title": "Network Coherence",
                        "type": "gauge",
                        "value": (report.inheritance_network.network_coherence if report.inheritance_network else 0.0),
                        "max": 100,
                    },
                    {
                        "title": "Consistency Score",
                        "type": "gauge",
                        "value": (report.consistency.consistency_score if report.consistency else 0.0),
                        "max": 100,
                    },
                    {
                        "title": "Boundary Enforcement",
                        "type": "gauge",
                        "value": (report.sovereignty.boundary_enforcement_level if report.sovereignty else 0.0),
                        "max": 100,
                    },
                ],
            }
        }
        return json.dumps(dashboard, indent=2, default=str)


def _model_to_dict(obj: Any) -> Any:
    """Recursively convert a Pydantic model (or list/dict) into plain Python objects."""
    if hasattr(obj, "model_dump"):
        return obj.model_dump(mode="json")
    if isinstance(obj, dict):
        return {k: _model_to_dict(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_model_to_dict(item) for item in obj]
    return obj
