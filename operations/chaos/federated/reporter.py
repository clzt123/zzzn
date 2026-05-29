"""Reporter for federated chaos engineering results."""

from __future__ import annotations

import json
from datetime import datetime

from operations.chaos.federated.schemas import FederatedChaosReport


class FederatedChaosReporter:
    """Exports federated chaos reports to JSON and Markdown formats."""

    @staticmethod
    def export_json(report: FederatedChaosReport) -> str:
        """Serialize a FederatedChaosReport to a JSON string.

        Handles datetime and pydantic model conversion via
        ``model_dump(mode='json')``.
        """
        payload = report.model_dump(mode="json")
        return json.dumps(payload, indent=2, ensure_ascii=False)

    @staticmethod
    def export_markdown(report: FederatedChaosReport) -> str:
        """Render a FederatedChaosReport as a Markdown string."""
        lines: list[str] = []

        lines.append(f"# Federated Chaos Engineering Report")
        lines.append(f"")
        lines.append(f"**Report ID:** `{report.report_id}`")
        lines.append(f"**Generated:** {datetime.utcnow().isoformat()}Z")
        lines.append(f"**Overall Result:** `{report.overall_result}`")
        lines.append(f"")
        lines.append(f"## Summary")
        lines.append(f"")
        lines.append(report.summary or "_No summary provided._")
        lines.append(f"")

        # Region outage replays
        lines.append(f"## Region Outage Replays ({len(report.outage_replays)})")
        lines.append(f"")
        if report.outage_replays:
            lines.append(f"| Replay ID | Region | Type | Duration (s) | Deterministic |")
            lines.append(f"|-----------|--------|------|-------------|---------------|")
            for r in report.outage_replays:
                lines.append(
                    f"| `{r.replay_id}` | {r.region} | {r.outage_type} | "
                    f"{r.duration_seconds} | {r.deterministic} |"
                )
        else:
            lines.append("_No region outage replays recorded._")
        lines.append(f"")

        # Partition simulations
        lines.append(f"## Federation Partitions ({len(report.partition_sims)})")
        lines.append(f"")
        if report.partition_sims:
            lines.append(f"| Sim ID | Partition | Isolated | Connected | Duration (s) | Recovery |")
            lines.append(f"|--------|-----------|----------|-----------|-------------|----------|")
            for p in report.partition_sims:
                lines.append(
                    f"| `{p.sim_id}` | {p.partition_name} | "
                    f"{', '.join(p.isolated_regions)} | "
                    f"{', '.join(p.connected_regions)} | "
                    f"{p.partition_duration_seconds} | "
                    f"{'enabled' if p.recovery_test_enabled else 'disabled'} |"
                )
        else:
            lines.append("_No partition simulations recorded._")
        lines.append(f"")

        # Cascading failures
        lines.append(f"## Cascading Failures ({len(report.cascading_sims)})")
        lines.append(f"")
        if report.cascading_sims:
            lines.append(f"| Sim ID | Trigger Service | Region | Cascade Depth | Blast Radius | Prob |")
            lines.append(f"|--------|----------------|--------|---------------|-------------|------|")
            for c in report.cascading_sims:
                lines.append(
                    f"| `{c.sim_id}` | {c.trigger_service} | {c.trigger_region} | "
                    f"{len(c.expected_cascade_path)} | {c.blast_radius_services} | "
                    f"{c.failure_probability} |"
                )
        else:
            lines.append("_No cascading failures recorded._")
        lines.append(f"")

        # Governance corruption
        lines.append(f"## Governance Corruption ({len(report.governance_sims)})")
        lines.append(f"")
        if report.governance_sims:
            lines.append(f"| Sim ID | Policy ID | Corruption Type | Detected | Recovery Validated |")
            lines.append(f"|--------|-----------|----------------|----------|-------------------|")
            for g in report.governance_sims:
                lines.append(
                    f"| `{g.sim_id}` | {g.target_policy_id} | {g.corruption_type} | "
                    f"{g.expected_detection} | {g.recovery_validated} |"
                )
        else:
            lines.append("_No governance corruption simulations recorded._")
        lines.append(f"")

        # Recovery validations
        lines.append(f"## Recovery Validations ({len(report.recovery_validations)})")
        lines.append(f"")
        if report.recovery_validations:
            lines.append(f"| Validation ID | Scenario | Regions | Successful | Recovery Time (s) |")
            lines.append(f"|---------------|----------|---------|------------|-------------------|")
            for v in report.recovery_validations:
                lines.append(
                    f"| `{v.validation_id}` | {v.scenario_type} | "
                    f"{', '.join(v.regions_tested)} | {v.recovery_successful} | "
                    f"{v.recovery_time_seconds} |"
                )
        else:
            lines.append("_No recovery validations recorded._")
        lines.append(f"")

        # Replay results
        lines.append(f"## Replay Results ({len(report.replay_results)})")
        lines.append(f"")
        if report.replay_results:
            lines.append(f"| Result ID | Manifest ID | Status | Executed | Passed | Failures |")
            lines.append(f"|-----------|-------------|--------|----------|--------|----------|")
            for rr in report.replay_results:
                lines.append(
                    f"| `{rr.result_id}` | `{rr.manifest_id}` | **{rr.status}** | "
                    f"{rr.steps_executed} | {rr.steps_passed} | {len(rr.failures)} |"
                )
        else:
            lines.append("_No replay results recorded._")
        lines.append(f"")

        return "\n".join(lines)
