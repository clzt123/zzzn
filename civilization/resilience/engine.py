"""CivilizationResilienceEngine — singleton orchestrator for civilization resilience assessment."""
from __future__ import annotations

import threading
import uuid
from datetime import datetime
from typing import Optional

from civilization.resilience.black_swan import BlackSwanPropagationForecaster
from civilization.resilience.cascading_failure import GlobalCascadingFailureModeler
from civilization.resilience.early_warning import SocietalCollapseEarlyWarningSystem
from civilization.resilience.infrastructure_stress import CriticalInfrastructureStressTestEngine
from civilization.resilience.long_cycle import LongCycleResilienceAnalyzer
from civilization.resilience.schemas import (
    PREFIX,
    CivilizationResilienceReport,
)
from civilization.resilience.stability_index import CivilizationalStabilityIndexCalculator
from civilization.resilience.trans_generational import TransGenerationalGovernanceContinuityTracker


class CivilizationResilienceEngine:
    """Singleton engine that composes all 7 resilience components for holistic assessment."""

    _instance: Optional["CivilizationResilienceEngine"] = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._long_cycle = LongCycleResilienceAnalyzer()
            self._black_swan = BlackSwanPropagationForecaster()
            self._cascading_failure = GlobalCascadingFailureModeler()
            self._stability_index = CivilizationalStabilityIndexCalculator()
            self._trans_generational = TransGenerationalGovernanceContinuityTracker()
            self._infrastructure_stress = CriticalInfrastructureStressTestEngine()
            self._early_warning = SocietalCollapseEarlyWarningSystem()
            self._initialized = True

    @classmethod
    def get_instance(cls) -> "CivilizationResilienceEngine":
        """Return the singleton instance with double-checked locking."""
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        """Reset the singleton instance (useful for testing)."""
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> CivilizationResilienceReport:
        """Run a full resilience assessment over all 7 data dimensions.

        Args:
            data: dict with optional keys:
                long_cycle_data, black_swan_data, cascading_failure_data,
                stability_index_data, trans_generational_data,
                infrastructure_stress_data, early_warning_data

        Returns:
            CivilizationResilienceReport with all results and overall score
        """
        if data is None:
            data = {}

        # Long Cycle
        lc_result = self._long_cycle.run(data.get("long_cycle_data"))
        long_cycle = self._long_cycle.to_schema(lc_result)

        # Black Swan
        bs_result = self._black_swan.run(data.get("black_swan_data"))
        black_swan = self._black_swan.to_schema(bs_result)

        # Cascading Failure
        cf_result = self._cascading_failure.run(data.get("cascading_failure_data"))
        cascading_failure = self._cascading_failure.to_schema(cf_result)

        # Stability Index
        si_result = self._stability_index.run(data.get("stability_index_data"))
        stability_index = self._stability_index.to_schema(si_result)

        # Trans-Generational
        tg_result = self._trans_generational.run(data.get("trans_generational_data"))
        trans_generational = self._trans_generational.to_schema(tg_result)

        # Infrastructure Stress
        inf_result = self._infrastructure_stress.run(data.get("infrastructure_stress_data"))
        infrastructure_stress = self._infrastructure_stress.to_schema(inf_result)

        # Early Warning
        ew_result = self._early_warning.run(data.get("early_warning_data"))
        early_warning = self._early_warning.to_schema(ew_result)

        # Compute overall resilience score as mean of 7 component scores
        scores = [
            long_cycle.long_cycle_resilience_index,
            (1.0 - black_swan.impact_magnitude),
            cascading_failure.containment_effectiveness,
            stability_index.composite_stability_index,
            trans_generational.continuity_score,
            (1.0 - infrastructure_stress.current_stress_level),
            (1.0 - early_warning.composite_risk_score),
        ]
        overall_resilience_score = round(sum(scores) / 7.0, 4)

        # Generate report_id
        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        # Build summary
        summary_parts = [
            f"Long Cycle Index: {long_cycle.long_cycle_resilience_index:.4f}",
            f"Black Swan Resilience: {(1.0 - black_swan.impact_magnitude):.4f}",
            f"Cascading Containment: {cascading_failure.containment_effectiveness:.4f}",
            f"Stability Index: {stability_index.composite_stability_index:.4f}",
            f"Continuity Score: {trans_generational.continuity_score:.4f}",
            f"Infrastructure Resilience: {(1.0 - infrastructure_stress.current_stress_level):.4f}",
            f"Early Warning Safety: {(1.0 - early_warning.composite_risk_score):.4f}",
        ]
        summary = " | ".join(summary_parts)

        return CivilizationResilienceReport(
            report_id=report_id,
            long_cycle=long_cycle,
            black_swan=black_swan,
            cascading_failure=cascading_failure,
            stability_index=stability_index,
            trans_generational=trans_generational,
            infrastructure_stress=infrastructure_stress,
            early_warning=early_warning,
            overall_resilience_score=overall_resilience_score,
            summary=summary,
        )
