"""chaos/replay/sse_replay — deterministic SSE event replay"""

from __future__ import annotations

from operations.chaos.replay.schemas import ReplayResult, SSEReplayStep


class SSEReplayer:
    """Replays SSE events deterministically for stability verification."""

    def replay(self, steps: list[SSEReplayStep]) -> ReplayResult:
        if not steps:
            return ReplayResult(
                scenario_id="sse-replay-empty",
                scenario_type="sse_replay",
                passed=True,
                expected_behavior="no SSE steps to replay",
                actual_behavior="no SSE steps to replay",
            )

        errors: list[str] = []
        events_processed = 0

        for step in sorted(steps, key=lambda s: s.step):
            if step.expected_response and step.data != step.expected_response:
                errors.append(
                    f"Step {step.step}: data mismatch for event '{step.event_type}'"
                )
            events_processed += 1

        passed = len(errors) == 0

        return ReplayResult(
            scenario_id="sse-replay",
            scenario_type="sse_replay",
            passed=passed,
            expected_behavior="All SSE steps match expected responses",
            actual_behavior="All events matched" if passed else f"{len(errors)} mismatch(es)",
            errors=errors,
            metrics={"events_processed": events_processed, "mismatches": len(errors)},
        )
