from __future__ import annotations

import hashlib
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class RealProductionReplay(BaseModel):
    __version__: str = "1.0.0"

    replay_id: str = ""
    production_events: List[str] = Field(default_factory=list)
    replay_sequence: List[str] = Field(default_factory=list)
    replay_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    replay_hash: str = ""
    determinism_verified: bool = False

    def model_post_init(self, __context) -> None:
        if not self.replay_id:
            self.replay_id = f"SRR-RP-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}"


class MESDeterministicReplay(BaseModel):
    __version__: str = "1.0.0"

    replay_id: str = ""
    mes_events: List[str] = Field(default_factory=list)
    replay_integrity: float = Field(default=0.0, ge=0.0, le=1.0)
    mes_hash_chain: str = ""
    deterministic_steps: int = Field(default=0, ge=0)

    def model_post_init(self, __context) -> None:
        if not self.replay_id:
            self.replay_id = f"SRR-MD-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}"


class OperatorDecisionReplay(BaseModel):
    __version__: str = "1.0.0"

    replay_id: str = ""
    operator_actions: List[str] = Field(default_factory=list)
    decision_replay_accuracy: float = Field(default=0.0, ge=0.0, le=1.0)
    operator_trace_hash: str = ""
    actions_replayed: int = Field(default=0, ge=0)

    def model_post_init(self, __context) -> None:
        if not self.replay_id:
            self.replay_id = f"SRR-OD-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}"


class ShiftBasedIncidentReplay(BaseModel):
    __version__: str = "1.0.0"

    replay_id: str = ""
    shift_snapshots: List[str] = Field(default_factory=list)
    incident_replay_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    shift_timeline_hash: str = ""
    shifts_replayed: int = Field(default=0, ge=0)

    def model_post_init(self, __context) -> None:
        if not self.replay_id:
            self.replay_id = f"SRR-SI-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}"


class CrossFactoryReplayComparison(BaseModel):
    __version__: str = "1.0.0"

    comparison_id: str = ""
    factory_ids: List[str] = Field(default_factory=list)
    cross_factory_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    comparison_hash: str = ""
    divergence_points: int = Field(default=0, ge=0)

    def model_post_init(self, __context) -> None:
        if not self.comparison_id:
            self.comparison_id = f"SRR-CF-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}"


class RollbackVerificationReplay(BaseModel):
    __version__: str = "1.0.0"

    replay_id: str = ""
    rollback_scenarios: List[str] = Field(default_factory=list)
    rollback_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    verification_hash: str = ""
    rollbacks_verified: int = Field(default=0, ge=0)
    rollback_safe: bool = True

    def model_post_init(self, __context) -> None:
        if not self.replay_id:
            self.replay_id = f"SRR-RV-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}"


class RealityFidelityScoring(BaseModel):
    __version__: str = "1.0.0"

    scoring_id: str = ""
    overall_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    production_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    decision_fidelity: float = Field(default=0.0, ge=0.0, le=1.0)
    replay_fidelity_score: float = Field(default=0.0, ge=0.0, le=1.0)
    fidelity_hash: str = ""

    def model_post_init(self, __context) -> None:
        if not self.scoring_id:
            self.scoring_id = f"SRR-RF-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}"


class RealityReplayReport(BaseModel):
    __version__: str = "1.0.0"

    report_id: str = ""
    generated_at: datetime = Field(default_factory=datetime.utcnow)
    real_production_replay: Optional[RealProductionReplay] = None
    mes_deterministic_replay: Optional[MESDeterministicReplay] = None
    operator_decision_replay: Optional[OperatorDecisionReplay] = None
    shift_based_incident_replay: Optional[ShiftBasedIncidentReplay] = None
    cross_factory_replay_comparison: Optional[CrossFactoryReplayComparison] = None
    rollback_verification_replay: Optional[RollbackVerificationReplay] = None
    reality_fidelity_scoring: Optional[RealityFidelityScoring] = None
    overall_replay_score: float = Field(default=0.0, ge=0.0, le=1.0)
    summary: str = ""

    def model_post_init(self, __context) -> None:
        if not self.report_id:
            self.report_id = f"SRR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}"


def _short_uuid() -> str:
    import uuid
    return uuid.uuid4().hex[:8]
