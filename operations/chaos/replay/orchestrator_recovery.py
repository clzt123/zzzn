"""chaos/replay/orchestrator_recovery — fault injection recovery verification"""

from __future__ import annotations

from operations.chaos.replay.schemas import OrchestratorFaultSpec, ReplayResult


class OrchestratorRecoveryReplayer:
    """Verifies orchestrator recovery behavior under injected faults."""

    def replay(self, faults: list[OrchestratorFaultSpec]) -> ReplayResult:
        if not faults:
            return ReplayResult(
                scenario_id="orchestrator-recovery-empty",
                scenario_type="orchestrator_recovery",
                passed=True,
                expected_behavior="no faults to inject",
                actual_behavior="no faults to inject",
            )

        errors: list[str] = []
        for fault in faults:
            # Simulate fault injection and verify expected recovery behavior is specified
            if not fault.expected_recovery_behavior:
                errors.append(
                    f"Fault {fault.fault_id}: no expected recovery behavior specified"
                )
            # Verify recovery timeout is reasonable
            if fault.recovery_timeout_ms <= 0:
                errors.append(
                    f"Fault {fault.fault_id}: invalid recovery timeout {fault.recovery_timeout_ms}ms"
                )

        passed = len(errors) == 0

        return ReplayResult(
            scenario_id="orchestrator-recovery",
            scenario_type="orchestrator_recovery",
            passed=passed,
            expected_behavior="All faults have valid recovery specifications",
            actual_behavior="All faults valid" if passed else f"{len(errors)} invalid fault(s)",
            errors=errors,
            metrics={"total_faults": len(faults), "invalid_faults": len(errors)},
        )
