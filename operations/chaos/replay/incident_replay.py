"""chaos/replay/incident_replay — step-by-step historical trace replay"""

from __future__ import annotations

import time

from operations.chaos.replay.schemas import ExecutionTrace, ReplayResult


class IncidentReplayer:
    """Replays historical incident traces step by step for verification."""

    def replay(self, traces: list[ExecutionTrace]) -> ReplayResult:
        if not traces:
            return ReplayResult(
                scenario_id="incident-replay-empty",
                scenario_type="incident_replay",
                passed=True,
                expected_behavior="no traces to replay",
                actual_behavior="no traces to replay",
            )

        errors: list[str] = []
        start_time = time.time()

        for trace in sorted(traces, key=lambda t: (t.timestamp, t.step)):
            if trace.error:
                errors.append(f"Step {trace.step}: replayed error '{trace.error}' from trace {trace.trace_id}")
                continue

            if trace.duration_ms > 60000:
                errors.append(
                    f"Step {trace.step}: duration {trace.duration_ms}ms exceeds 60s threshold"
                )

        duration_ms = (time.time() - start_time) * 1000
        passed = len(errors) == 0

        return ReplayResult(
            scenario_id=f"incident-replay-{traces[0].incident_id}",
            scenario_type="incident_replay",
            passed=passed,
            expected_behavior="All steps replay without error",
            actual_behavior="All steps passed" if passed else f"{len(errors)} step(s) had errors",
            duration_ms=round(duration_ms, 2),
            errors=errors,
            metrics={"total_steps": len(traces), "error_steps": len(errors)},
        )
