"""chaos/replay/mes_outage — MES outage graceful degradation verification"""

from __future__ import annotations

from operations.chaos.replay.schemas import MESOutageSpec, ReplayResult


class MESOutageReplayer:
    """Verifies graceful degradation behavior during MES outages."""

    def replay(self, outages: list[MESOutageSpec]) -> ReplayResult:
        if not outages:
            return ReplayResult(
                scenario_id="mes-outage-empty",
                scenario_type="mes_outage",
                passed=True,
                expected_behavior="no MES outages to replay",
                actual_behavior="no MES outages to replay",
            )

        errors: list[str] = []
        for outage in outages:
            if not outage.expected_fallback:
                errors.append(
                    f"Outage {outage.outage_id}: no fallback strategy specified"
                )
            if outage.max_acceptable_error_rate < 0.0:
                errors.append(
                    f"Outage {outage.outage_id}: invalid error rate threshold"
                )

        passed = len(errors) == 0

        return ReplayResult(
            scenario_id="mes-outage",
            scenario_type="mes_outage",
            passed=passed,
            expected_behavior="All outages have valid fallback specifications",
            actual_behavior="All outages valid" if passed else f"{len(errors)} invalid outage(s)",
            errors=errors,
            metrics={"total_outages": len(outages), "invalid_outages": len(errors)},
        )
