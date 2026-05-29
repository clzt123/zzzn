"""Region outage replay engine for federated chaos testing."""

from __future__ import annotations

import threading
from typing import Optional

from operations.chaos.federated.schemas import RegionOutageReplay


class RegionOutageReplayer:
    """Simulates a region-level outage and records the result.

    Implementation class name differs from the schema ``RegionOutageReplay``
    by convention; the schema is the data record, this is the engine.
    """

    _instance: Optional[RegionOutageReplayer] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._outages: list[RegionOutageReplay] = []

    # -- singleton -----------------------------------------------------------

    @classmethod
    def get_instance(cls) -> RegionOutageReplayer:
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
        region: str,
        outage_type: str,
        duration_seconds: float,
        affected_services: Optional[list[str]] = None,
    ) -> RegionOutageReplay:
        """Inject a region outage and return the replay record."""
        outage = RegionOutageReplay(
            region=region,
            outage_type=outage_type,  # type: ignore[arg-type]
            duration_seconds=duration_seconds,
            affected_services=affected_services or [],
            expected_recovery_behavior=self.expected_recovery(outage_type=outage_type),
        )
        self._outages.append(outage)
        return outage

    def expected_recovery(self, outage_type: str) -> str:
        """Return the expected recovery behaviour string for a given outage type."""
        behaviours = {
            "full": "Full region failover to standby region within SLA",
            "partial": "Partial service degradation with automatic traffic shifting",
            "network": "Network re-routing via redundant BGP paths or SD-WAN failover",
            "compute": "Compute workload re-scheduling to available AZs within 60s",
        }
        return behaviours.get(outage_type, "Unknown recovery behaviour")

    # -- storage helpers -----------------------------------------------------

    @property
    def outages(self) -> list[RegionOutageReplay]:
        return list(self._outages)

    def clear(self) -> None:
        self._outages.clear()
