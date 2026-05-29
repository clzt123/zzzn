from __future__ import annotations

import threading
from typing import Any, Dict, Optional

from .cost_quality_optimizer import CostVsQualityOptimizer
from .throughput_analyzer import ProductionThroughputAnalyzer
from .scrap_reducer import ScrapReductionAnalyzer
from .downtime_preventer import DowntimePreventionOptimizer
from .roi_scorer import ROIScorer
from .value_attributor import ValueAttributor
from .efficiency_forecaster import OperationalEfficiencyForecaster
from .schemas import BusinessValueReport, PREFIX


class BusinessValueEngine:
    """Singleton engine that composes all 7 business value components."""

    _instance: Optional[BusinessValueEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._cost_quality = CostVsQualityOptimizer()
        self._throughput = ProductionThroughputAnalyzer()
        self._scrap = ScrapReductionAnalyzer()
        self._downtime = DowntimePreventionOptimizer()
        self._roi = ROIScorer()
        self._value_attributor = ValueAttributor()
        self._efficiency = OperationalEfficiencyForecaster()

    @classmethod
    def get_instance(cls) -> BusinessValueEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def _normalize_roi_ratio(self, roi_ratio: float) -> float:
        """Normalize ROI ratio to [0, 1] range."""
        return min(roi_ratio / 5.0, 1.0) if roi_ratio > 0 else 0.0

    def _compute_overall_score(self, results: Dict[str, Dict[str, Any]]) -> float:
        scores = [
            results["cost_quality"].get("optimization_ratio", 0.0),
            results["throughput"].get("efficiency_score", 0.0),
            results["scrap"].get("reduction_percentage", 0.0),
            results["downtime"].get("prevention_score", 0.0),
            self._normalize_roi_ratio(results["roi"].get("roi_ratio", 0.0)),
            results["value_attribution"].get("attribution_confidence", 0.0),
            results["efficiency"].get("predicted_efficiency_gain", 0.0),
        ]
        return sum(scores) / len(scores) if scores else 0.0

    def assess(self, data: Optional[Dict[str, Any]] = None) -> BusinessValueReport:
        tenant_id = "default"
        if data and isinstance(data, dict):
            tenant_id = str(data.get("tenant_id", "default"))

        tenant_data = {"tenant_id": tenant_id}
        if data and isinstance(data, dict):
            for k, v in data.items():
                if k not in ("tenant_id",):
                    if isinstance(v, dict):
                        v["tenant_id"] = tenant_id
                tenant_data[k] = v

        cq_result = self._cost_quality.run(data)
        tp_result = self._throughput.run(data)
        sr_result = self._scrap.run(data)
        dp_result = self._downtime.run(data)
        roi_result = self._roi.run(data)
        va_result = self._value_attributor.run(data)
        ef_result = self._efficiency.run(data)

        all_results = {
            "cost_quality": cq_result,
            "throughput": tp_result,
            "scrap": sr_result,
            "downtime": dp_result,
            "roi": roi_result,
            "value_attribution": va_result,
            "efficiency": ef_result,
        }

        overall = self._compute_overall_score(all_results)

        return BusinessValueReport(
            cost_vs_quality_optimization=self._cost_quality.to_schema(cq_result),
            production_throughput_intelligence=self._throughput.to_schema(tp_result),
            scrap_reduction_intelligence=self._scrap.to_schema(sr_result),
            downtime_prevention_optimization=self._downtime.to_schema(dp_result),
            roi_scoring=self._roi.to_schema(roi_result),
            value_attribution=self._value_attributor.to_schema(va_result),
            operational_efficiency_forecast=self._efficiency.to_schema(ef_result),
            overall_business_value_score=min(max(overall, 0.0), 1.0),
            summary=f"Business value assessment for tenant: {tenant_id}",
        )
