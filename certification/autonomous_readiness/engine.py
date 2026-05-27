from __future__ import annotations

import threading
from typing import Any, Dict, Optional

from .autonomy_assessor import AutonomyLevelAssessor
from .replay_certifier import DeterministicReplayCertifier
from .rollback_certifier import RollbackCertificationEngine
from .chaos_certifier import ChaosValidationCertifier
from .explainability_certifier import ExplainabilityCertifier
from .tenant_certifier import TenantIsolationCertifier
from .governance_certifier import GovernanceApprovalCertifier
from .schemas import AutonomousReadinessReport


def _derive_level(score: float) -> str:
    if score < 0.2:
        return "LEVEL_0"
    elif score < 0.4:
        return "LEVEL_1"
    elif score < 0.6:
        return "LEVEL_2"
    elif score < 0.8:
        return "LEVEL_3"
    else:
        return "LEVEL_4"


class AutonomousReadinessEngine:
    _instance: Optional[AutonomousReadinessEngine] = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self) -> None:
        self._autonomy_assessor = AutonomyLevelAssessor()
        self._replay_certifier = DeterministicReplayCertifier()
        self._rollback_certifier = RollbackCertificationEngine()
        self._chaos_certifier = ChaosValidationCertifier()
        self._explainability_certifier = ExplainabilityCertifier()
        self._tenant_certifier = TenantIsolationCertifier()
        self._governance_certifier = GovernanceApprovalCertifier()

    @classmethod
    def get_instance(cls) -> AutonomousReadinessEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: Optional[Dict[str, Any]] = None) -> AutonomousReadinessReport:
        autonomy_data = data.get("autonomy") if data else None
        replay_data = data.get("replay") if data else None
        rollback_data = data.get("rollback") if data else None
        chaos_data = data.get("chaos") if data else None
        explainability_data = data.get("explainability") if data else None
        tenant_data = data.get("tenant") if data else None
        governance_data = data.get("governance") if data else None

        autonomy_result = self._autonomy_assessor.run(autonomy_data)
        replay_result = self._replay_certifier.run(replay_data)
        rollback_result = self._rollback_certifier.run(rollback_data)
        chaos_result = self._chaos_certifier.run(chaos_data)
        explainability_result = self._explainability_certifier.run(explainability_data)
        tenant_result = self._tenant_certifier.run(tenant_data)
        governance_result = self._governance_certifier.run(governance_data)

        autonomy_schema = self._autonomy_assessor.to_schema(autonomy_result)
        replay_schema = self._replay_certifier.to_schema(replay_result)
        rollback_schema = self._rollback_certifier.to_schema(rollback_result)
        chaos_schema = self._chaos_certifier.to_schema(chaos_result)
        explainability_schema = self._explainability_certifier.to_schema(explainability_result)
        tenant_schema = self._tenant_certifier.to_schema(tenant_result)
        governance_schema = self._governance_certifier.to_schema(governance_result)

        scores = [
            autonomy_schema.level_score,
            replay_schema.replay_certification_score,
            rollback_schema.rollback_certification_score,
            chaos_schema.chaos_resilience_score,
            explainability_schema.explainability_score,
            tenant_schema.isolation_score,
            governance_schema.governance_score,
        ]
        overall = sum(scores) / len(scores)
        certified_level = _derive_level(overall)

        return AutonomousReadinessReport(
            autonomy_level_assessment=autonomy_schema,
            deterministic_replay_certification=replay_schema,
            rollback_certification=rollback_schema,
            chaos_validation_certification=chaos_schema,
            explainability_certification=explainability_schema,
            tenant_isolation_certification=tenant_schema,
            governance_approval_certification=governance_schema,
            overall_readiness_score=overall,
            certified_level=certified_level,
            summary=f"Autonomous readiness assessed at {certified_level} with overall score {overall:.2f}",
        )
