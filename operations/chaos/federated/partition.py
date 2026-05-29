"""Federation partition simulation engine for federated chaos testing."""

from __future__ import annotations

import threading
from typing import Optional

from operations.chaos.federated.schemas import FederationPartitionSimulation


class FederationPartitionSimulator:
    """Simulates a network partition across federated regions.

    Implementation class name differs from the schema
    ``FederationPartitionSimulation`` by convention.
    """

    _instance: Optional[FederationPartitionSimulator] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._simulations: list[FederationPartitionSimulation] = []

    # -- singleton -----------------------------------------------------------

    @classmethod
    def get_instance(cls) -> FederationPartitionSimulator:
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
        partition_name: str,
        isolated_regions: list[str],
        connected_regions: list[str],
        duration_seconds: float,
    ) -> FederationPartitionSimulation:
        """Create a federation partition simulation record."""
        sim = FederationPartitionSimulation(
            partition_name=partition_name,
            isolated_regions=isolated_regions,
            connected_regions=connected_regions,
            partition_duration_seconds=duration_seconds,
            expected_degradation=self.expected_behavior(
                isolated_regions=isolated_regions,
                connected_regions=connected_regions,
            ),
        )
        self._simulations.append(sim)
        return sim

    def expected_behavior(
        self,
        isolated_regions: list[str],
        connected_regions: list[str],
    ) -> str:
        """Infer the expected degradation narrative from the partition topology."""
        if not isolated_regions:
            return "No isolation applied; federation remains fully connected"
        isolated_list = ", ".join(isolated_regions)
        connected_list = ", ".join(connected_regions) if connected_regions else "none"
        return (
            f"Regions [{isolated_list}] isolated from [{connected_list}]; "
            "expect eventual-consistency lag and write-queue buildup"
        )

    # -- storage helpers -----------------------------------------------------

    @property
    def simulations(self) -> list[FederationPartitionSimulation]:
        return list(self._simulations)

    def clear(self) -> None:
        self._simulations.clear()
