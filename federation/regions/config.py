"""federation/regions/config — region configuration manager"""

from __future__ import annotations

import uuid

from federation.regions.schemas import RegionConfig


class RegionConfigManager:
    """Manages region registration, lookup, and lifecycle."""

    def __init__(self) -> None:
        self._regions: dict[str, RegionConfig] = {}

    def register(
        self,
        region_name: str,
        priority: str = "secondary",
        endpoints: dict[str, str] | None = None,
        data_residency_zones: list[str] | None = None,
    ) -> RegionConfig:
        region_id = f"region-{uuid.uuid4().hex[:8]}"
        config = RegionConfig(
            region_id=region_id,
            region_name=region_name,
            priority=priority,  # type: ignore[arg-type]
            endpoints=endpoints or {},
            is_active=True,
            data_residency_zones=data_residency_zones or [],
        )
        self._regions[region_id] = config
        return config

    def get(self, region_id: str) -> RegionConfig | None:
        return self._regions.get(region_id)

    def list_active(self) -> list[RegionConfig]:
        return [r for r in self._regions.values() if r.is_active]

    def deactivate(self, region_id: str) -> None:
        region = self._regions.get(region_id)
        if region is not None:
            region.is_active = False
