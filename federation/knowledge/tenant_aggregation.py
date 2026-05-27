"""federation/knowledge/tenant_aggregation — anonymized multi-tenant aggregation"""

from __future__ import annotations

import uuid
from collections import Counter

from federation.knowledge.schemas import TenantSafeAggregation


class TenantSafeAggregator:
    """Aggregates metrics across tenants while preserving anonymity."""

    def __init__(self, min_tenant_threshold: int = 3) -> None:
        self._min_threshold = min_tenant_threshold
        self._tenant_data: dict[str, dict[str, list[float]]] = {}

    def add_metric(self, tenant_id: str, metric_name: str, value: float) -> None:
        self._tenant_data.setdefault(metric_name, {}).setdefault(tenant_id, []).append(value)

    def aggregate(self, metric_name: str) -> TenantSafeAggregation:
        tenant_values = self._tenant_data.get(metric_name, {})
        tenant_count = len(tenant_values)

        if tenant_count < self._min_threshold:
            return TenantSafeAggregation(
                aggregation_id=f"tsa-{uuid.uuid4().hex[:8]}",
                metric_name=metric_name,
                tenant_count=tenant_count,
                anonymized_aggregates={},
                minimum_tenant_threshold=self._min_threshold,
                safe_to_publish=False,
                privacy_risk_score=1.0,
            )

        aggregates: dict[str, float] = {}
        for tid, values in tenant_values.items():
            if values:
                aggregates[f"tenant_{hash(tid) % 100000}"] = round(sum(values) / len(values), 4)

        privacy_risk = 1.0 / tenant_count if tenant_count > 0 else 1.0

        return TenantSafeAggregation(
            aggregation_id=f"tsa-{uuid.uuid4().hex[:8]}",
            metric_name=metric_name,
            tenant_count=tenant_count,
            anonymized_aggregates=aggregates,
            minimum_tenant_threshold=self._min_threshold,
            safe_to_publish=True,
            privacy_risk_score=round(privacy_risk, 4),
        )

    def aggregate_all(self) -> list[TenantSafeAggregation]:
        return [self.aggregate(name) for name in self._tenant_data]

    def clear(self) -> None:
        self._tenant_data.clear()
