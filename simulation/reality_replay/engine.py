from __future__ import annotations

import hashlib
import random
import threading
from datetime import datetime
from typing import Any, Dict, Optional

from .schemas import RealityReplayReport, _short_uuid
from .production_replayer import RealProductionReplayer
from .mes_replayer import MESDeterministicReplayer
from .operator_replayer import OperatorDecisionReplayer
from .shift_replayer import ShiftBasedIncidentReplayer
from .cross_factory_comparer import CrossFactoryReplayComparer
from .rollback_verifier import RollbackVerificationReplayer
from .fidelity_scorer import RealityFidelityScorer


class RealityReplayEngine:
    """Singleton engine composing all 7 replay components. Prefix SRR."""

    _instance: Optional[RealityReplayEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._production_replayer = RealProductionReplayer()
        self._mes_replayer = MESDeterministicReplayer()
        self._operator_replayer = OperatorDecisionReplayer()
        self._shift_replayer = ShiftBasedIncidentReplayer()
        self._cross_factory_comparer = CrossFactoryReplayComparer()
        self._rollback_verifier = RollbackVerificationReplayer()
        self._fidelity_scorer = RealityFidelityScorer()
        self._last_hash: str = ""

    @classmethod
    def get_instance(cls) -> RealityReplayEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: Dict[str, Any] | None = None) -> RealityReplayReport:
        data = data or {}

        # Apply seed for deterministic replay
        seed = data.get("seed")
        if seed is not None:
            random.seed(seed)

        prod_result = self._production_replayer.run(data)
        mes_result = self._mes_replayer.run(data)
        op_result = self._operator_replayer.run(data)
        shift_result = self._shift_replayer.run(data)
        cf_result = self._cross_factory_comparer.run(data)
        rv_result = self._rollback_verifier.run(data)
        fs_result = self._fidelity_scorer.run(data)

        # Compute overall replay score as mean of all fidelity/integrity scores
        scores = [
            prod_result["replay_fidelity"],
            mes_result["replay_integrity"],
            op_result["decision_replay_accuracy"],
            shift_result["incident_replay_fidelity"],
            cf_result["cross_factory_fidelity"],
            rv_result["rollback_fidelity"],
            fs_result["overall_fidelity"],
        ]
        overall_score = sum(scores) / len(scores)

        report_id = f"SRR-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}"

        # Compute a deterministic hash of the entire report content for verification
        content_hasher = hashlib.sha256()
        for s in scores:
            content_hasher.update(f"{s:.6f}".encode("utf-8"))
        content_hasher.update(report_id.encode("utf-8"))
        report_hash = content_hasher.hexdigest()

        summary_parts = []
        summary_parts.append(f"ProductionFidelity={prod_result['replay_fidelity']:.2f}")
        summary_parts.append(f"MESIntegrity={mes_result['replay_integrity']:.2f}")
        summary_parts.append(f"OperatorAccuracy={op_result['decision_replay_accuracy']:.2f}")
        summary_parts.append(f"ShiftFidelity={shift_result['incident_replay_fidelity']:.2f}")
        summary_parts.append(f"CrossFactoryFidelity={cf_result['cross_factory_fidelity']:.2f}")
        summary_parts.append(f"RollbackFidelity={rv_result['rollback_fidelity']:.2f}")
        summary_parts.append(f"OverallFidelity={fs_result['overall_fidelity']:.2f}")
        summary = "; ".join(summary_parts)

        report = RealityReplayReport(
            report_id=report_id,
            generated_at=datetime.utcnow(),
            real_production_replay=self._production_replayer.to_schema(prod_result),
            mes_deterministic_replay=self._mes_replayer.to_schema(mes_result),
            operator_decision_replay=self._operator_replayer.to_schema(op_result),
            shift_based_incident_replay=self._shift_replayer.to_schema(shift_result),
            cross_factory_replay_comparison=self._cross_factory_comparer.to_schema(cf_result),
            rollback_verification_replay=self._rollback_verifier.to_schema(rv_result),
            reality_fidelity_scoring=self._fidelity_scorer.to_schema(fs_result),
            overall_replay_score=round(overall_score, 4),
            summary=summary,
        )

        self._last_hash = report_hash
        return report

    @property
    def last_hash(self) -> str:
        return self._last_hash
