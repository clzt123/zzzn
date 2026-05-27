"""operations/cost/engine — singleton cost intelligence engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Literal

from operations.cost.schemas import (
    CostHotspot,
    CostIntelligenceReport,
    MonthlyProjection,
)
from operations.cost.forecast import TokenCostForecaster
from operations.cost.vendor_optimizer import VendorCostOptimizer
from operations.cost.rca_cost import RCACostAnalyzer
from operations.cost.tenant_attribution import TenantCostAttributor
from operations.cost.anomaly_detection import CostAnomalyDetector
from operations.cost.idle_detection import IdleResourceDetector
from operations.cost.efficiency import EfficiencyScorer


class CostIntelligenceEngine:
    """Singleton engine orchestrating all cost intelligence capabilities."""

    _instance: CostIntelligenceEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.forecaster = TokenCostForecaster()
        self.vendor_optimizer = VendorCostOptimizer()
        self.rca_analyzer = RCACostAnalyzer()
        self.tenant_attributor = TenantCostAttributor()
        self.anomaly_detector = CostAnomalyDetector()
        self.idle_detector = IdleResourceDetector()
        self.efficiency_scorer = EfficiencyScorer()

    @classmethod
    def get_instance(cls) -> CostIntelligenceEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def analyze(self, data: dict | None = None) -> CostIntelligenceReport:
        data = data or {}
        report_id = f"COST-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        # Forecasts
        forecasts = []
        for vendor_daily in data.get("vendor_daily_costs", {}).items():
            forecasts.append(self.forecaster.forecast(vendor_daily[0], vendor_daily[1]))

        # Vendor breakdowns
        vendor_breakdowns = self.vendor_optimizer.analyze(
            vendor_costs=data.get("vendor_costs", {}),
            vendor_tokens=data.get("vendor_tokens", {}),
        )

        # RCA analysis
        rca_analyses = [self.rca_analyzer.analyze(
            total_rca_attempts=data.get("rca_attempts", 0),
            successful_rcas=data.get("rca_successes", 0),
            total_token_cost=data.get("rca_token_cost", 0.0),
        )]

        # Tenant attributions
        tenant_data = data.get("tenants", [])
        attributions = [self.tenant_attributor.attribute(
            tenant_id=t.get("id", f"tenant-{i}"),
            total_cost=t.get("cost", 0.0),
            token_usage=t.get("tokens", 0),
            rca_count=t.get("rcas", 0),
        ) for i, t in enumerate(tenant_data)]
        self.tenant_attributor.compute_percentages(attributions)

        # Anomalies
        anomalies = []
        for vendor, hist in data.get("vendor_histories", {}).items():
            current = data.get("vendor_costs", {}).get(vendor, 0.0)
            anomalies.append(self.anomaly_detector.detect(vendor, current, hist))

        # Idle resources
        idle_resources = self.idle_detector.detect_all(data.get("resources", []))

        # Efficiency scores
        efficiency_scores = []
        for res in data.get("efficiency_data", []):
            efficiency_scores.append(self.efficiency_scorer.score(
                resource_type=res.get("type", "gpu"),
                avg_utilization_pct=res.get("avg_util", 0.0),
                peak_utilization_pct=res.get("peak_util", 0.0),
            ))

        # Hotspots
        hotspots = self._find_hotspots(vendor_breakdowns, idle_resources)

        # Monthly projection
        total_monthly = sum(f.projected_monthly_cost for f in forecasts)
        monthly_proj = MonthlyProjection(
            projection_id=f"proj-{uuid.uuid4().hex[:8]}",
            month=datetime.utcnow().strftime("%Y-%m"),
            projected_total_cost=round(total_monthly, 2),
            lower_bound=round(total_monthly * 0.8, 2),
            upper_bound=round(total_monthly * 1.2, 2),
        )

        total_waste = sum(r.estimated_monthly_waste for r in idle_resources if r.is_idle)
        total_hotspot_savings = sum(h.potential_savings for h in hotspots)

        # Overall result
        if any(a.is_anomaly and a.severity in ("high", "critical") for a in anomalies):
            overall_result: Literal["pending", "healthy", "warning", "critical"] = "critical"
        elif any(a.is_anomaly for a in anomalies) or total_waste > 1000:
            overall_result = "warning"
        elif forecasts:
            overall_result = "healthy"
        else:
            overall_result = "pending"

        return CostIntelligenceReport(
            report_id=report_id,
            forecasts=forecasts,
            vendor_breakdowns=vendor_breakdowns,
            rca_analyses=rca_analyses,
            tenant_attributions=attributions,
            anomalies=anomalies,
            idle_resources=idle_resources,
            efficiency_scores=efficiency_scores,
            hotspots=hotspots,
            monthly_projection=monthly_proj,
            total_monthly_cost=round(total_monthly, 2),
            potential_monthly_savings=round(total_waste + total_hotspot_savings, 2),
            summary=f"Analyzed {len(forecasts)} vendor forecasts, {len(anomalies)} anomaly checks, {len(idle_resources)} resources",
            overall_result=overall_result,
        )

    def _find_hotspots(
        self,
        breakdowns: list,
        idle_resources: list,
    ) -> list[CostHotspot]:
        hotspots: list[CostHotspot] = []
        for b in breakdowns:
            if b.total_cost > 100:
                hotspots.append(CostHotspot(
                    hotspot_id=f"hotspot-{uuid.uuid4().hex[:8]}",
                    area=f"vendor:{b.vendor}",
                    current_monthly_cost=round(b.total_cost * 30, 2),
                    potential_savings=round(b.total_cost * 30 * 0.2, 2),
                    recommendation=f"Consider switching from {b.vendor} to cheaper alternative",
                ))
        for r in idle_resources:
            if r.is_idle:
                hotspots.append(CostHotspot(
                    hotspot_id=f"hotspot-{uuid.uuid4().hex[:8]}",
                    area=f"idle:{r.resource_id}",
                    current_monthly_cost=r.estimated_monthly_waste,
                    potential_savings=r.estimated_monthly_waste,
                    recommendation=f"Decommission or hibernate idle {r.resource_type} resource {r.resource_id}",
                ))
        return hotspots
