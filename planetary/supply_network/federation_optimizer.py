from __future__ import annotations

import hashlib
import uuid
from datetime import datetime
from typing import Any, Optional

from planetary.supply_network.schemas import PREFIX, MultiContinentFederationOptimization


class MultiContinentFederationOptimizer:
    """Optimizes multi-continent federation strategies for supply networks."""

    def run(self, data: Optional[dict[str, Any]] = None) -> dict[str, Any]:
        src = data or {}
        participating_continents = list(src.get("participating_continents", []))
        optimization_objective = str(src.get("optimization_objective", ""))
        current_efficiency = float(src.get("current_efficiency", 0.0))
        optimized_efficiency = float(src.get("optimized_efficiency", 0.0))
        efficiency_gain_pct = float(src.get("efficiency_gain_pct", 0.0))
        trade_barrier_impact = float(src.get("trade_barrier_impact", 0.0))
        federation_round = int(src.get("federation_round", 0))

        # Clamp scores to [0,1]
        if current_efficiency < 0.0:
            current_efficiency = 0.0
        if current_efficiency > 1.0:
            current_efficiency = 1.0
        if optimized_efficiency < 0.0:
            optimized_efficiency = 0.0
        if optimized_efficiency > 1.0:
            optimized_efficiency = 1.0
        if trade_barrier_impact < 0.0:
            trade_barrier_impact = 0.0
        if trade_barrier_impact > 1.0:
            trade_barrier_impact = 1.0
        if federation_round < 0:
            federation_round = 0

        # Deterministic SHA-256 hash from data content only
        content = (
            f"{','.join(sorted(participating_continents))}|"
            f"{optimization_objective}|"
            f"{current_efficiency}|"
            f"{optimized_efficiency}|"
            f"{efficiency_gain_pct}|"
            f"{trade_barrier_impact}|"
            f"{federation_round}"
        )
        federation_hash = hashlib.sha256(content.encode()).hexdigest()

        federation_id = (
            f"{PREFIX}-MF-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-"
            f"{uuid.uuid4().hex[:8]}"
        )

        return {
            "federation_id": federation_id,
            "participating_continents": participating_continents,
            "optimization_objective": optimization_objective,
            "current_efficiency": current_efficiency,
            "optimized_efficiency": optimized_efficiency,
            "efficiency_gain_pct": efficiency_gain_pct,
            "trade_barrier_impact": trade_barrier_impact,
            "federation_round": federation_round,
            "federation_hash": federation_hash,
        }

    def to_schema(
        self, result: dict[str, Any]
    ) -> MultiContinentFederationOptimization:
        return MultiContinentFederationOptimization(**result)
