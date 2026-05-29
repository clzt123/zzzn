"""evaluation/quality_gates/thresholds.py — preset thresholds for staging and production environments

Staging: relaxed thresholds — allows experimentation without blocking.
Production: strict thresholds — enforces quality governance.
"""
from evaluation.quality_gates.schemas import EnvironmentThresholds, GateComparison, GateThresholds

STAGING_THRESHOLDS = EnvironmentThresholds(
    environment="staging",
    hallucination_rate=GateThresholds(
        gate_name="hallucination_rate",
        warning=0.25,
        critical=0.35,
        comparison=GateComparison.GT,
        unit="score (0=clean, 1=hallucinated)",
    ),
    citation_verification_rate=GateThresholds(
        gate_name="citation_verification_rate",
        warning=0.60,
        critical=0.45,
        comparison=GateComparison.LT,
        unit="score (0=no citations, 1=perfect)",
    ),
    regression_score=GateThresholds(
        gate_name="regression_score",
        warning=3.0,
        critical=5.0,
        comparison=GateComparison.GT,
        unit="delta % vs baseline",
    ),
    synthetic_robustness_score=GateThresholds(
        gate_name="synthetic_robustness_score",
        warning=0.75,
        critical=0.60,
        comparison=GateComparison.LT,
        unit="pass rate (0-1)",
    ),
    tenant_isolation_verification=GateThresholds(
        gate_name="tenant_isolation_verification",
        warning=1.0,
        critical=1.0,
        comparison=GateComparison.LT,
        unit="boolean (1=passed, 0=failed)",
    ),
)

PRODUCTION_THRESHOLDS = EnvironmentThresholds(
    environment="production",
    hallucination_rate=GateThresholds(
        gate_name="hallucination_rate",
        warning=0.20,
        critical=0.30,
        comparison=GateComparison.GT,
        unit="score (0=clean, 1=hallucinated)",
    ),
    citation_verification_rate=GateThresholds(
        gate_name="citation_verification_rate",
        warning=0.70,
        critical=0.55,
        comparison=GateComparison.LT,
        unit="score (0=no citations, 1=perfect)",
    ),
    regression_score=GateThresholds(
        gate_name="regression_score",
        warning=1.0,
        critical=3.0,
        comparison=GateComparison.GT,
        unit="delta % vs baseline",
    ),
    synthetic_robustness_score=GateThresholds(
        gate_name="synthetic_robustness_score",
        warning=0.80,
        critical=0.70,
        comparison=GateComparison.LT,
        unit="pass rate (0-1)",
    ),
    tenant_isolation_verification=GateThresholds(
        gate_name="tenant_isolation_verification",
        warning=1.0,
        critical=1.0,
        comparison=GateComparison.LT,
        unit="boolean (1=passed, 0=failed)",
    ),
)


def get_thresholds(environment: str) -> EnvironmentThresholds:
    """Get threshold preset for a given environment."""
    if environment == "production":
        return PRODUCTION_THRESHOLDS
    return STAGING_THRESHOLDS
