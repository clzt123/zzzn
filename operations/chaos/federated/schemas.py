"""Schemas for Federated Chaos Engineering (Batch F).

Defines 8 Pydantic v2 models for distributed chaos scenarios,
recovery validation, replay manifests, and aggregated reporting.
"""

from __future__ import annotations

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# 1. RegionOutageReplay
# ---------------------------------------------------------------------------

class RegionOutageReplay(BaseModel):
    """A single region outage replay with deterministic or randomised behaviour."""

    __version__: str = "1.0.0"

    replay_id: str = Field(
        default_factory=lambda: f"ROR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    region: str
    outage_type: Literal["full", "partial", "network", "compute"]
    duration_seconds: float = Field(..., ge=0)
    affected_services: list[str] = Field(default_factory=list)
    expected_recovery_behavior: str
    deterministic: bool = True
    injected_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = dict(frozen=False)


# ---------------------------------------------------------------------------
# 2. FederationPartitionSimulation
# ---------------------------------------------------------------------------

class FederationPartitionSimulation(BaseModel):
    """Simulates a network partition that splits the federation into
    isolated and connected region groups."""

    __version__: str = "1.0.0"

    sim_id: str = Field(
        default_factory=lambda: f"FPS-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    partition_name: str
    isolated_regions: list[str] = Field(default_factory=list)
    connected_regions: list[str] = Field(default_factory=list)
    partition_duration_seconds: float = Field(..., ge=0)
    expected_degradation: str
    recovery_test_enabled: bool = True


# ---------------------------------------------------------------------------
# 3. CascadingFailureSimulation
# ---------------------------------------------------------------------------

class CascadingFailureSimulation(BaseModel):
    """Triggers a cascading failure starting from one service/region and
    observes how far the blast radius extends."""

    __version__: str = "1.0.0"

    sim_id: str = Field(
        default_factory=lambda: f"CFS-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    trigger_service: str
    trigger_region: str
    expected_cascade_path: list[str] = Field(default_factory=list)
    failure_probability: float = Field(default=0.5, ge=0, le=1)
    mitigation_tested: bool = False
    blast_radius_services: int = Field(default=0, ge=0)


# ---------------------------------------------------------------------------
# 4. GovernanceCorruptionSimulation
# ---------------------------------------------------------------------------

class GovernanceCorruptionSimulation(BaseModel):
    """Simulates governance-layer corruption (policy tampering, signature
    stripping, version rollback, or propagation blocking)."""

    __version__: str = "1.0.0"

    sim_id: str = Field(
        default_factory=lambda: f"GCS-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    target_policy_id: str
    corruption_type: Literal[
        "version_rollback", "signature_strip", "policy_delete", "propagation_block"
    ]
    expected_detection: bool = True
    recovery_validated: bool = False


# ---------------------------------------------------------------------------
# 5. DistributedRecoveryValidation
# ---------------------------------------------------------------------------

class DistributedRecoveryValidation(BaseModel):
    """Validates that distributed recovery mechanisms work correctly after
    a chaos scenario has been injected."""

    __version__: str = "1.0.0"

    validation_id: str = Field(
        default_factory=lambda: f"DRV-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    scenario_type: Literal["region_outage", "partition", "cascading", "governance"]
    regions_tested: list[str] = Field(default_factory=list)
    recovery_successful: bool = False
    recovery_time_seconds: float = Field(default=0.0, ge=0.0)
    gaps_found: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# 6. FederatedReplayManifest
# ---------------------------------------------------------------------------

class FederatedReplayManifest(BaseModel):
    """A manifest that describes a federated chaos replay scenario with
    ordered steps to execute."""

    __version__: str = "1.0.0"

    manifest_id: str = Field(
        default_factory=lambda: f"FRM-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    scenario_type: str
    regions: list[str] = Field(default_factory=list)
    steps: list[dict] = Field(default_factory=list)
    deterministic: bool = True
    created_at: datetime = Field(default_factory=datetime.utcnow)


# ---------------------------------------------------------------------------
# 7. FederatedReplayResult
# ---------------------------------------------------------------------------

class FederatedReplayResult(BaseModel):
    """The outcome of executing a FederatedReplayManifest."""

    __version__: str = "1.0.0"

    result_id: str = Field(
        default_factory=lambda: f"FRR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    manifest_id: str
    status: Literal["passed", "failed", "partial", "aborted"]
    steps_executed: int = Field(default=0, ge=0)
    steps_passed: int = Field(default=0, ge=0)
    failures: list[dict] = Field(default_factory=list)
    executed_at: datetime = Field(default_factory=datetime.utcnow)


# ---------------------------------------------------------------------------
# 8. FederatedChaosReport
# ---------------------------------------------------------------------------

class FederatedChaosReport(BaseModel):
    """Aggregated report for a full federated chaos engineering run."""

    __version__: str = "1.0.0"

    report_id: str = Field(
        default_factory=lambda: f"FCR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"
    )
    outage_replays: list[RegionOutageReplay] = Field(default_factory=list)
    partition_sims: list[FederationPartitionSimulation] = Field(default_factory=list)
    cascading_sims: list[CascadingFailureSimulation] = Field(default_factory=list)
    governance_sims: list[GovernanceCorruptionSimulation] = Field(default_factory=list)
    recovery_validations: list[DistributedRecoveryValidation] = Field(default_factory=list)
    replay_results: list[FederatedReplayResult] = Field(default_factory=list)
    summary: str = ""
    overall_result: Literal["resilient", "degraded", "vulnerable", "unknown"] = "unknown"
