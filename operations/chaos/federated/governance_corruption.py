"""Governance corruption simulation engine for federated chaos testing."""

from __future__ import annotations

import threading
from typing import Optional

from operations.chaos.federated.schemas import GovernanceCorruptionSimulation


class GovernanceCorruptionSimulator:
    """Simulates governance-layer corruption such as policy tampering.

    Implementation class name differs from the schema
    ``GovernanceCorruptionSimulation`` by convention.
    """

    _instance: Optional[GovernanceCorruptionSimulator] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._simulations: list[GovernanceCorruptionSimulation] = []

    # -- singleton -----------------------------------------------------------

    @classmethod
    def get_instance(cls) -> GovernanceCorruptionSimulator:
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

    def simulate(
        self,
        target_policy_id: str,
        corruption_type: str,
        expected_detection: bool = True,
    ) -> GovernanceCorruptionSimulation:
        """Inject a governance corruption scenario and return the record."""
        sim = GovernanceCorruptionSimulation(
            target_policy_id=target_policy_id,
            corruption_type=corruption_type,  # type: ignore[arg-type]
            expected_detection=expected_detection,
        )
        self._simulations.append(sim)
        return sim

    # -- storage helpers -----------------------------------------------------

    @property
    def simulations(self) -> list[GovernanceCorruptionSimulation]:
        return list(self._simulations)

    def clear(self) -> None:
        self._simulations.clear()
