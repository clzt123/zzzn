from __future__ import annotations

import uuid
from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


PREFIX = "OBV"


class CostVsQualityOptimization(BaseModel):
    __version__: str = "1.0.0"

    optimization_id: str = Field(default="")
    cost_savings: float = Field(default=0.0, ge=0)
    quality_score: float = Field(default=0.0, ge=0, le=1)
    optimization_ratio: float = Field(default=0.0, ge=0, le=1)
    cost_quality_curve: list[str] = Field(default_factory=list)
    tenant_id: str = Field(default="default")

    def model_post_init(self, __context) -> None:
        if not self.optimization_id:
            self.optimization_id = f"{PREFIX}-CQ-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


class ProductionThroughputIntelligence(BaseModel):
    __version__: str = "1.0.0"

    throughput_id: str = Field(default="")
    throughput_rate: float = Field(default=0.0, ge=0)
    bottleneck_count: int = Field(default=0, ge=0)
    throughput_trend: list[str] = Field(default_factory=list)
    efficiency_score: float = Field(default=0.0, ge=0, le=1)
    tenant_id: str = Field(default="default")

    def model_post_init(self, __context) -> None:
        if not self.throughput_id:
            self.throughput_id = f"{PREFIX}-PT-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


class ScrapReductionIntelligence(BaseModel):
    __version__: str = "1.0.0"

    scrap_id: str = Field(default="")
    scrap_rate_before: float = Field(default=0.0, ge=0, le=1)
    scrap_rate_after: float = Field(default=0.0, ge=0, le=1)
    reduction_percentage: float = Field(default=0.0, ge=0, le=1)
    scrap_categories: list[str] = Field(default_factory=list)
    tenant_id: str = Field(default="default")

    def model_post_init(self, __context) -> None:
        if not self.scrap_id:
            self.scrap_id = f"{PREFIX}-SR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


class DowntimePreventionOptimization(BaseModel):
    __version__: str = "1.0.0"

    downtime_id: str = Field(default="")
    downtime_hours_before: float = Field(default=0.0, ge=0)
    downtime_hours_after: float = Field(default=0.0, ge=0)
    prevention_score: float = Field(default=0.0, ge=0, le=1)
    prevented_incidents: int = Field(default=0, ge=0)
    tenant_id: str = Field(default="default")

    def model_post_init(self, __context) -> None:
        if not self.downtime_id:
            self.downtime_id = f"{PREFIX}-DP-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


class ROIScoring(BaseModel):
    __version__: str = "1.0.0"

    roi_id: str = Field(default="")
    investment_cost: float = Field(default=0.0, ge=0)
    return_value: float = Field(default=0.0, ge=0)
    roi_ratio: float = Field(default=0.0, ge=0)
    payback_period_days: float = Field(default=0.0, ge=0)
    roi_attribution: list[str] = Field(default_factory=list)
    tenant_id: str = Field(default="default")

    def model_post_init(self, __context) -> None:
        if not self.roi_id:
            self.roi_id = f"{PREFIX}-RO-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


class ValueAttribution(BaseModel):
    __version__: str = "1.0.0"

    attribution_id: str = Field(default="")
    value_sources: list[str] = Field(default_factory=list)
    attributed_value: float = Field(default=0.0, ge=0)
    attribution_confidence: float = Field(default=0.0, ge=0, le=1)
    value_lineage_hash: str = Field(default="")
    tenant_id: str = Field(default="default")

    def model_post_init(self, __context) -> None:
        if not self.attribution_id:
            self.attribution_id = f"{PREFIX}-VA-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


class OperationalEfficiencyForecast(BaseModel):
    __version__: str = "1.0.0"

    forecast_id: str = Field(default="")
    forecast_horizon_days: float = Field(default=0.0, ge=0)
    predicted_efficiency_gain: float = Field(default=0.0, ge=0, le=1)
    forecast_confidence: float = Field(default=0.0, ge=0, le=1)
    efficiency_trajectory: list[str] = Field(default_factory=list)
    tenant_id: str = Field(default="default")

    def model_post_init(self, __context) -> None:
        if not self.forecast_id:
            self.forecast_id = f"{PREFIX}-EF-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"


class BusinessValueReport(BaseModel):
    __version__: str = "1.0.0"

    report_id: str = Field(default="")
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    cost_vs_quality_optimization: Optional[CostVsQualityOptimization] = Field(default=None)
    production_throughput_intelligence: Optional[ProductionThroughputIntelligence] = Field(default=None)
    scrap_reduction_intelligence: Optional[ScrapReductionIntelligence] = Field(default=None)
    downtime_prevention_optimization: Optional[DowntimePreventionOptimization] = Field(default=None)
    roi_scoring: Optional[ROIScoring] = Field(default=None)
    value_attribution: Optional[ValueAttribution] = Field(default=None)
    operational_efficiency_forecast: Optional[OperationalEfficiencyForecast] = Field(default=None)
    overall_business_value_score: float = Field(default=0.0, ge=0, le=1)
    summary: str = Field(default="")

    def model_post_init(self, __context) -> None:
        if not self.report_id:
            self.report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
