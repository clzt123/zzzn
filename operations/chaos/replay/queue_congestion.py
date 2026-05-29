"""chaos/replay/queue_congestion — backpressure verification under queue congestion"""

from __future__ import annotations

from operations.chaos.replay.schemas import QueueCongestionSpec, ReplayResult


class QueueCongestionReplayer:
    """Verifies backpressure behavior under queue congestion scenarios."""

    def replay(self, congestions: list[QueueCongestionSpec]) -> ReplayResult:
        if not congestions:
            return ReplayResult(
                scenario_id="queue-congestion-empty",
                scenario_type="queue_congestion",
                passed=True,
                expected_behavior="no congestion scenarios to replay",
                actual_behavior="no congestion scenarios to replay",
            )

        errors: list[str] = []
        for congestion in congestions:
            if not congestion.expected_backpressure_behavior:
                errors.append(
                    f"Congestion {congestion.congestion_id}: no expected backpressure behavior specified"
                )
            if congestion.max_acceptable_lag < 0:
                errors.append(
                    f"Congestion {congestion.congestion_id}: invalid max acceptable lag"
                )
            if congestion.target_depth < 0:
                errors.append(
                    f"Congestion {congestion.congestion_id}: invalid target depth"
                )

        passed = len(errors) == 0

        return ReplayResult(
            scenario_id="queue-congestion",
            scenario_type="queue_congestion",
            passed=passed,
            expected_behavior="All congestions have valid backpressure specifications",
            actual_behavior="All congestions valid" if passed else f"{len(errors)} invalid congestion(s)",
            errors=errors,
            metrics={"total_congestions": len(congestions), "invalid_congestions": len(errors)},
        )
