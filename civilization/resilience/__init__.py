"""civilization.resilience — resilience, stability, and early warning for autonomous civilizations."""
from __future__ import annotations

from civilization.resilience.black_swan import BlackSwanPropagationForecaster
from civilization.resilience.cascading_failure import GlobalCascadingFailureModeler
from civilization.resilience.early_warning import SocietalCollapseEarlyWarningSystem
from civilization.resilience.engine import CivilizationResilienceEngine
from civilization.resilience.infrastructure_stress import CriticalInfrastructureStressTestEngine
from civilization.resilience.long_cycle import LongCycleResilienceAnalyzer
from civilization.resilience.reporter import CivilizationResilienceReporter
from civilization.resilience.schemas import (
    PREFIX,
    BlackSwanPropagationForecast,
    CivilizationalStabilityIndex,
    CivilizationResilienceReport,
    CriticalInfrastructureStressTest,
    GlobalCascadingFailureModel,
    LongCycleSystemResilience,
    SocietalCollapseEarlyWarning,
    TransGenerationalGovernanceContinuity,
)

__version__ = "1.0.0"

__all__ = [
    "PREFIX",
    "LongCycleSystemResilience",
    "BlackSwanPropagationForecast",
    "GlobalCascadingFailureModel",
    "CivilizationalStabilityIndex",
    "TransGenerationalGovernanceContinuity",
    "CriticalInfrastructureStressTest",
    "SocietalCollapseEarlyWarning",
    "CivilizationResilienceReport",
    "LongCycleResilienceAnalyzer",
    "BlackSwanPropagationForecaster",
    "GlobalCascadingFailureModeler",
    "CivilizationalStabilityIndexCalculator",
    "TransGenerationalGovernanceContinuityTracker",
    "CriticalInfrastructureStressTestEngine",
    "SocietalCollapseEarlyWarningSystem",
    "CivilizationResilienceEngine",
    "CivilizationResilienceReporter",
]
