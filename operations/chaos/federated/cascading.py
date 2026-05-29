"""Cascading failure simulation engine for federated chaos testing."""

from __future__ import annotations

import threading
from typing import Optional

from operations.chaos.federated.schemas import CascadingFailureSimulation


class CascadingFailureSimulator:
    """Simulates a cascading failure triggered from one service/region.

    Implementation class name differs from the schema
    ``CascadingFailureSimulation`` by convention.
    """

    _instance: Optional[CascadingFailureSimulator] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._simulations: list[CascadingFailureSimulation] = []

    # -- singleton -----------------------------------------------------------

    @classmethod
    def get_instance(cls) -> CascadingFailureSimulator:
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
        trigger_service: str,
        trigger_region: str,
        cascade_path: Optional[list[str]] = None,
        failure_prob: float = 0.5,
    ) -> CascadingFailureSimulation:
        """Trigger a cascading failure and return the simulation record."""
        actual_cascade = cascade_path or []
        blast_radius = len(actual_cascade)
        sim = CascadingFailureSimulation(
            trigger_service=trigger_service,
            trigger_region=trigger_region,
            expected_cascade_path=actual_cascade,
            failure_probability=failure_prob,
            blast_radius_services=blast_radius,
        )
        self._simulations.append(sim)
        return sim

    # -- storage helpers -----------------------------------------------------

    @property
    def simulations(self) -> list[CascadingFailureSimulation]:
        return list(self._simulations)

    def clear(self) -> None:
        self._simulations.clear()
