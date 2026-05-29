"""Distributed recovery validation for federated chaos testing."""

from __future__ import annotations

import threading
from typing import Optional

from operations.chaos.federated.schemas import DistributedRecoveryValidation


class DistributedRecoveryValidator:
    """Validates distributed recovery after a chaos scenario.

    Implementation class name differs from the schema
    ``DistributedRecoveryValidation`` by convention.
    """

    _instance: Optional[DistributedRecoveryValidator] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._validations: list[DistributedRecoveryValidation] = []

    # -- singleton -----------------------------------------------------------

    @classmethod
    def get_instance(cls) -> DistributedRecoveryValidator:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    # -- public API ----------------------------------------------------------

    def validate(
        self,
        scenario_type: str,
        regions_tested: list[str],
        recovery_successful: bool,
        recovery_time_seconds: float = 0.0,
        gaps: Optional[list[str]] = None,
    ) -> DistributedRecoveryValidation:
        """Run a distributed recovery validation and return the record."""
        validation = DistributedRecoveryValidation(
            scenario_type=scenario_type,  # type: ignore[arg-type]
            regions_tested=regions_tested,
            recovery_successful=recovery_successful,
            recovery_time_seconds=recovery_time_seconds,
            gaps_found=gaps or [],
        )
        self._validations.append(validation)
        return validation

    # -- storage helpers -----------------------------------------------------

    @property
    def validations(self) -> list[DistributedRecoveryValidation]:
        return list(self._validations)

    def clear(self) -> None:
        self._validations.clear()
