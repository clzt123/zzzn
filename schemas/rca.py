"""schemas/rca.py — RCA request/response schemas (v1.0.0, Typed Schema First)"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal


class RCAAnalyzeRequest(BaseModel):
    defect_code: str = Field(..., description="Defect code, e.g. D-032")
    station: str | None = Field(None, description="Station, e.g. SMT-AOI-03")
    production_line: str | None = None
    material_batch: str | None = None
    equipment_id: str | None = None
    symptom: str = Field(..., min_length=5, max_length=2000)
    image_url: str | None = None


class RootCause(BaseModel):
    cause: str
    evidence: str
    confidence: float = Field(ge=0.0, le=1.0)


class SimilarCase(BaseModel):
    case_id: str
    defect_code: str
    similarity: float
    resolution: str
    source: str


class CAPARecommendation(BaseModel):
    action: str
    priority: Literal["immediate", "short_term", "long_term"]
    responsible: str = "PQE"


class RCAAnalyzeResponse(BaseModel):
    model_config = {"protected_namespaces": ()}
    root_causes: list[RootCause] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    similar_cases: list[SimilarCase] = Field(default_factory=list)
    recommended_capa: list[CAPARecommendation] = Field(default_factory=list)
    risk_level: Literal["high", "medium", "low", "none"] = "low"
    requires_human_review: bool = False
    analysis_id: str
    model_used: str
    citations: list[str] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.utcnow)
