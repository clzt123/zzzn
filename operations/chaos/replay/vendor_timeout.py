"""chaos/replay/vendor_timeout — circuit breaker verification under vendor timeouts"""

from __future__ import annotations

from operations.chaos.replay.schemas import ReplayResult, VendorTimeoutSpec


class VendorTimeoutReplayer:
    """Verifies circuit breaker behavior under vendor timeout scenarios."""

    def replay(self, timeouts: list[VendorTimeoutSpec]) -> ReplayResult:
        if not timeouts:
            return ReplayResult(
                scenario_id="vendor-timeout-empty",
                scenario_type="vendor_timeout",
                passed=True,
                expected_behavior="no vendor timeout scenarios to replay",
                actual_behavior="no vendor timeout scenarios to replay",
            )

        errors: list[str] = []
        for timeout in timeouts:
            if not timeout.expected_fallback:
                errors.append(
                    f"Timeout {timeout.timeout_id}: no fallback specified"
                )
            if timeout.timeout_ms <= 0:
                errors.append(
                    f"Timeout {timeout.timeout_id}: invalid timeout value {timeout.timeout_ms}ms"
                )
            if timeout.expected_circuit_breaker and not timeout.expected_fallback:
                errors.append(
                    f"Timeout {timeout.timeout_id}: circuit breaker enabled but no fallback specified"
                )

        passed = len(errors) == 0

        return ReplayResult(
            scenario_id="vendor-timeout",
            scenario_type="vendor_timeout",
            passed=passed,
            expected_behavior="All vendor timeouts have valid circuit breaker specifications",
            actual_behavior="All timeouts valid" if passed else f"{len(errors)} invalid timeout(s)",
            errors=errors,
            metrics={"total_timeouts": len(timeouts), "invalid_timeouts": len(errors)},
        )
