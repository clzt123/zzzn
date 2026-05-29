"""ConstitutionalAIEngine — singleton orchestrator for the constitutional AI framework."""
from __future__ import annotations

import threading
from datetime import datetime
from typing import Any, Optional
from uuid import uuid4

from governance.constitutional.ai.alignment_stability import AlignmentStabilityAnalyzer
from governance.constitutional.ai.constitutional_memory import ConstitutionalMemoryEngine
from governance.constitutional.ai.constitutional_rollback import ConstitutionalRollbackEngine
from governance.constitutional.ai.constitutional_validator import ConstitutionalValidationEngine
from governance.constitutional.ai.drift_predictor import ConstitutionalDriftPredictor
from governance.constitutional.ai.evolution_engine import ConstitutionEvolutionEngine
from governance.constitutional.ai.policy_mutator import PolicyMutationEngine
from governance.constitutional.ai.reporter import ConstitutionalAIReporter
from governance.constitutional.ai.schemas import ConstitutionalAIReport


class ConstitutionalAIEngine:
    """Singleton orchestrator composing all 7 constitutional AI components.

    Uses double-checked locking for thread-safe singleton instantiation.
    """

    _instance: Optional[ConstitutionalAIEngine] = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self) -> None:
        # Only proceed if we are the first __init__ call (guarded by the lock in __new__)
        self._evolution: ConstitutionEvolutionEngine = ConstitutionEvolutionEngine()
        self._validator: ConstitutionalValidationEngine = ConstitutionalValidationEngine()
        self._mutator: PolicyMutationEngine = PolicyMutationEngine()
        self._rollback: ConstitutionalRollbackEngine = ConstitutionalRollbackEngine()
        self._stability: AlignmentStabilityAnalyzer = AlignmentStabilityAnalyzer()
        self._drift: ConstitutionalDriftPredictor = ConstitutionalDriftPredictor()
        self._memory: ConstitutionalMemoryEngine = ConstitutionalMemoryEngine()
        self._reporter: ConstitutionalAIReporter = ConstitutionalAIReporter()

    def __new__(cls) -> ConstitutionalAIEngine:
        if cls._instance is None:
            with cls._lock:
                # Double-check
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance

    def assess(self, data: dict[str, Any]) -> ConstitutionalAIReport:
        """Run a full constitutional assessment across all 7 components.

        Parameters
        ----------
        data : dict
            Top-level keys:
            - constitution : dict — fed to evolution, validator, memory
            - mutation : dict — fed to policy mutator
            - rollback : dict — fed to rollback engine
            - stability : dict — fed to stability analyzer
            - drift : dict — fed to drift predictor

        Returns
        -------
        ConstitutionalAIReport
        """
        constitution_payload: dict[str, Any] = data.get("constitution", {})

        # 1. Evolve
        evolved = self._evolution.evolve(constitution_payload)
        constitution = self._evolution.to_schema(evolved)

        # 2. Validate
        validation_raw = self._validator.validate(constitution_payload)
        validation = self._validator.to_schema(validation_raw)
        validations = [validation]

        # 3. Mutate
        mutation_raw = self._mutator.mutate(data.get("mutation", {}))
        mutation = self._mutator.to_schema(mutation_raw)
        mutations = [mutation]

        # 4. Rollback
        rollback_raw = self._rollback.rollback(data.get("rollback", {}))
        rollback = self._rollback.to_schema(rollback_raw)
        rollbacks = [rollback]

        # 5. Stability
        stability_raw = self._stability.analyze(data.get("stability", {}))
        stability = self._stability.to_schema(stability_raw)

        # 6. Drift
        drift_raw = self._drift.predict(data.get("drift", {}))
        drift = self._drift.to_schema(drift_raw)
        drifts = [drift]

        # 7. Memory
        memory_raw = self._memory.store(constitution_payload)
        memory = self._memory.to_schema(memory_raw)
        memories = [memory]

        # 8. Overall score
        overall_score: float = round(
            (
                constitution.alignment_score
                + validation.validation_score
                + mutation.mutation_score
                + stability.alignment_score
            )
            / max(
                1,
                sum(
                    1
                    for v in [
                        constitution.alignment_score,
                        validation.validation_score,
                        mutation.mutation_score,
                        stability.alignment_score,
                    ]
                    if v != 0.0
                ),
            ),
            4,
        )

        # Build report ID: CAI-YYYYMMDD-HHMMSS-xxxxxxxx
        now = datetime.utcnow()
        report_id = f"CAI-{now.strftime('%Y%m%d')}-{now.strftime('%H%M%S')}-{uuid4().hex[:8]}"

        return ConstitutionalAIReport(
            report_id=report_id,
            generated_at=now,
            constitution=constitution,
            validations=validations,
            mutations=mutations,
            rollbacks=rollbacks,
            stability=stability,
            drifts=drifts,
            memories=memories,
            overall_constitutional_score=overall_score,
            summary=f"Constitutional assessment completed. Score: {overall_score}.",
        )


# Module-level convenience accessor
def get_engine() -> ConstitutionalAIEngine:
    return ConstitutionalAIEngine()
