"""Unit tests for civilization.resilience package."""
from __future__ import annotations

import json
import os
import tempfile

import pytest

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
from civilization.resilience.stability_index import CivilizationalStabilityIndexCalculator
from civilization.resilience.trans_generational import TransGenerationalGovernanceContinuityTracker


# ---------------------------------------------------------------------------
# Schema default tests
# ---------------------------------------------------------------------------

class TestLongCycleSystemResilienceDefaults:
    def test_default_values(self):
        obj = LongCycleSystemResilience()
        assert obj.resilience_id.startswith(f"{PREFIX}-LC-")
        assert obj.system_identifier == ""
        assert obj.observation_period_years == 0
        assert obj.adaptive_capacity == 0.0
        assert obj.absorptive_capacity == 0.0
        assert obj.restorative_capacity == 0.0
        assert obj.perturbation_history == []
        assert obj.long_cycle_resilience_index == 0.0
        assert obj.resilience_hash == ""

    def test_custom_values(self):
        obj = LongCycleSystemResilience(
            system_identifier="System-A",
            observation_period_years=10,
            adaptive_capacity=0.7,
            absorptive_capacity=0.5,
            restorative_capacity=0.6,
            perturbation_history=["event1", "event2"],
            long_cycle_resilience_index=0.6,
        )
        assert obj.system_identifier == "System-A"
        assert obj.observation_period_years == 10
        assert obj.adaptive_capacity == 0.7
        assert obj.absorptive_capacity == 0.5
        assert obj.restorative_capacity == 0.6
        assert obj.perturbation_history == ["event1", "event2"]
        assert obj.long_cycle_resilience_index == 0.6

    def test_version_field(self):
        obj = LongCycleSystemResilience()
        assert obj.__version__ == "1.0.0"


class TestBlackSwanPropagationForecastDefaults:
    def test_default_values(self):
        obj = BlackSwanPropagationForecast()
        assert obj.forecast_id.startswith(f"{PREFIX}-BS-")
        assert obj.event_type == ""
        assert obj.origin_region == ""
        assert obj.propagation_paths == []
        assert obj.estimated_probability == 0.0
        assert obj.impact_magnitude == 0.0
        assert obj.cascade_depth == 0
        assert obj.detection_lead_time_days == 0
        assert obj.affected_systems == []
        assert obj.forecast_hash == ""

    def test_custom_values(self):
        obj = BlackSwanPropagationForecast(
            event_type="pandemic",
            origin_region="Region-X",
            estimated_probability=0.3,
            impact_magnitude=0.8,
            cascade_depth=3,
            detection_lead_time_days=14,
        )
        assert obj.event_type == "pandemic"
        assert obj.origin_region == "Region-X"
        assert obj.estimated_probability == 0.3
        assert obj.impact_magnitude == 0.8
        assert obj.cascade_depth == 3
        assert obj.detection_lead_time_days == 14

    def test_version_field(self):
        obj = BlackSwanPropagationForecast()
        assert obj.__version__ == "1.0.0"


class TestGlobalCascadingFailureModelDefaults:
    def test_default_values(self):
        obj = GlobalCascadingFailureModel()
        assert obj.model_id.startswith(f"{PREFIX}-CF-")
        assert obj.trigger_node == ""
        assert obj.cascade_path_nodes == []
        assert obj.failure_propagation_speed == 0.0
        assert obj.containment_effectiveness == 0.0
        assert obj.systemic_risk_score == 0.0
        assert obj.recovery_time_estimate_days == 0
        assert obj.critical_dependencies == []
        assert obj.model_hash == ""

    def test_custom_values(self):
        obj = GlobalCascadingFailureModel(
            trigger_node="Grid-Node-5",
            failure_propagation_speed=0.7,
            containment_effectiveness=0.4,
            recovery_time_estimate_days=30,
            systemic_risk_score=0.42,
        )
        assert obj.trigger_node == "Grid-Node-5"
        assert obj.failure_propagation_speed == 0.7
        assert obj.containment_effectiveness == 0.4
        assert obj.recovery_time_estimate_days == 30

    def test_version_field(self):
        obj = GlobalCascadingFailureModel()
        assert obj.__version__ == "1.0.0"


class TestCivilizationalStabilityIndexDefaults:
    def test_default_values(self):
        obj = CivilizationalStabilityIndex()
        assert obj.stability_id.startswith(f"{PREFIX}-SI-")
        assert obj.civilization_identifier == ""
        assert obj.political_stability == 0.0
        assert obj.economic_stability == 0.0
        assert obj.social_cohesion == 0.0
        assert obj.institutional_resilience == 0.0
        assert obj.environmental_stress == 0.0
        assert obj.composite_stability_index == 0.0
        assert obj.stability_hash == ""

    def test_custom_values(self):
        obj = CivilizationalStabilityIndex(
            civilization_identifier="Civ-Alpha",
            political_stability=0.6,
            economic_stability=0.7,
            social_cohesion=0.8,
            institutional_resilience=0.5,
            environmental_stress=0.3,
            composite_stability_index=0.46,
        )
        assert obj.civilization_identifier == "Civ-Alpha"
        assert obj.political_stability == 0.6
        assert obj.composite_stability_index == 0.46

    def test_version_field(self):
        obj = CivilizationalStabilityIndex()
        assert obj.__version__ == "1.0.0"


class TestTransGenerationalGovernanceContinuityDefaults:
    def test_default_values(self):
        obj = TransGenerationalGovernanceContinuity()
        assert obj.continuity_id.startswith(f"{PREFIX}-TG-")
        assert obj.governance_lineage == []
        assert obj.generation_count == 0
        assert obj.continuity_score == 0.0
        assert obj.policy_preservation_rate == 0.0
        assert obj.institutional_memory_depth_years == 0
        assert obj.succession_stability == 0.0
        assert obj.constitutional_amendments_preserved == 0
        assert obj.continuity_hash == ""

    def test_custom_values(self):
        obj = TransGenerationalGovernanceContinuity(
            governance_lineage=["Dynasty-A", "Dynasty-B"],
            generation_count=5,
            continuity_score=0.75,
            policy_preservation_rate=0.8,
            institutional_memory_depth_years=200,
            succession_stability=0.9,
            constitutional_amendments_preserved=12,
        )
        assert obj.governance_lineage == ["Dynasty-A", "Dynasty-B"]
        assert obj.generation_count == 5
        assert obj.continuity_score == 0.75

    def test_version_field(self):
        obj = TransGenerationalGovernanceContinuity()
        assert obj.__version__ == "1.0.0"


class TestCriticalInfrastructureStressTestDefaults:
    def test_default_values(self):
        obj = CriticalInfrastructureStressTest()
        assert obj.stress_test_id.startswith(f"{PREFIX}-IS-")
        assert obj.infrastructure_type == ""
        assert obj.stress_scenario == ""
        assert obj.failure_threshold == 0.0
        assert obj.current_stress_level == 0.0
        assert obj.redundancy_available is False
        assert obj.time_to_failure_hours == 0
        assert obj.cascading_impact_score == 0.0
        assert obj.stress_test_hash == ""

    def test_custom_values(self):
        obj = CriticalInfrastructureStressTest(
            infrastructure_type="Power Grid",
            stress_scenario="Earthquake 8.0",
            failure_threshold=0.8,
            current_stress_level=0.4,
            redundancy_available=True,
            time_to_failure_hours=12,
            cascading_impact_score=0.6,
        )
        assert obj.infrastructure_type == "Power Grid"
        assert obj.redundancy_available is True
        assert obj.time_to_failure_hours == 12

    def test_version_field(self):
        obj = CriticalInfrastructureStressTest()
        assert obj.__version__ == "1.0.0"


class TestSocietalCollapseEarlyWarningDefaults:
    def test_default_values(self):
        obj = SocietalCollapseEarlyWarning()
        assert obj.warning_id.startswith(f"{PREFIX}-EW-")
        assert obj.monitored_indicators == []
        assert obj.warning_level == "GREEN"
        assert obj.composite_risk_score == 0.0
        assert obj.leading_indicator_values == {}
        assert obj.false_positive_rate == 0.0
        assert obj.time_to_critical_horizon_months == 0
        assert obj.recommended_actions == []
        assert obj.warning_hash == ""

    def test_custom_values(self):
        obj = SocietalCollapseEarlyWarning(
            monitored_indicators=["food_supply", "water_scarcity"],
            warning_level="YELLOW",
            composite_risk_score=0.4,
            leading_indicator_values={"food_supply": 0.3, "water_scarcity": 0.5},
            false_positive_rate=0.05,
            time_to_critical_horizon_months=24,
            recommended_actions=["Increase food reserves", "Diversify water sources"],
        )
        assert obj.warning_level == "YELLOW"
        assert obj.leading_indicator_values == {"food_supply": 0.3, "water_scarcity": 0.5}
        assert obj.false_positive_rate == 0.05

    def test_leading_indicator_values_is_dict(self):
        obj = SocietalCollapseEarlyWarning()
        assert isinstance(obj.leading_indicator_values, dict)
        assert obj.leading_indicator_values == {}

    def test_version_field(self):
        obj = SocietalCollapseEarlyWarning()
        assert obj.__version__ == "1.0.0"


class TestCivilizationResilienceReportDefaults:
    def test_default_values(self):
        obj = CivilizationResilienceReport()
        assert obj.report_id == ""
        assert obj.long_cycle is None
        assert obj.black_swan is None
        assert obj.cascading_failure is None
        assert obj.stability_index is None
        assert obj.trans_generational is None
        assert obj.infrastructure_stress is None
        assert obj.early_warning is None
        assert obj.overall_resilience_score == 0.0
        assert obj.summary == ""

    def test_custom_overall_score(self):
        obj = CivilizationResilienceReport(overall_resilience_score=0.75, summary="All systems operational")
        assert obj.overall_resilience_score == 0.75
        assert obj.summary == "All systems operational"


# ---------------------------------------------------------------------------
# Long Cycle Component tests
# ---------------------------------------------------------------------------

class TestLongCycleResilienceAnalyzer:
    def test_run_none(self):
        analyzer = LongCycleResilienceAnalyzer()
        result = analyzer.run(None)
        assert result["system_identifier"] == ""
        assert result["observation_period_years"] == 0
        assert result["adaptive_capacity"] == 0.0
        assert result["absorptive_capacity"] == 0.0
        assert result["restorative_capacity"] == 0.0
        assert result["perturbation_history"] == []
        assert result["long_cycle_resilience_index"] == 0.0
        assert len(result["resilience_hash"]) == 64

    def test_run_with_data(self):
        analyzer = LongCycleResilienceAnalyzer()
        result = analyzer.run({
            "system_identifier": "Eco-Sys",
            "observation_period_years": 50,
            "adaptive_capacity": 0.8,
            "absorptive_capacity": 0.6,
            "restorative_capacity": 0.7,
            "perturbation_history": ["drought", "flood"],
        })
        assert result["system_identifier"] == "Eco-Sys"
        assert result["observation_period_years"] == 50
        assert result["adaptive_capacity"] == 0.8
        assert result["long_cycle_resilience_index"] > 0
        assert len(result["resilience_hash"]) == 64

    def test_to_schema(self):
        analyzer = LongCycleResilienceAnalyzer()
        result = analyzer.run({"system_identifier": "Test-Sys", "adaptive_capacity": 0.5})
        schema = analyzer.to_schema(result)
        assert isinstance(schema, LongCycleSystemResilience)
        assert schema.system_identifier == "Test-Sys"
        assert schema.adaptive_capacity == 0.5
        assert schema.long_cycle_resilience_index == result["long_cycle_resilience_index"]

    def test_clamping(self):
        analyzer = LongCycleResilienceAnalyzer()
        result = analyzer.run({
            "adaptive_capacity": 1.5,
            "absorptive_capacity": -0.5,
            "restorative_capacity": 2.0,
        })
        assert result["adaptive_capacity"] == 1.0
        assert result["absorptive_capacity"] == 0.0
        assert result["restorative_capacity"] == 1.0

    def test_hash_deterministic(self):
        analyzer = LongCycleResilienceAnalyzer()
        r1 = analyzer.run({"system_identifier": "SYS-A", "adaptive_capacity": 0.5})
        r2 = analyzer.run({"system_identifier": "SYS-A", "adaptive_capacity": 0.5})
        assert r1["resilience_hash"] == r2["resilience_hash"]


# ---------------------------------------------------------------------------
# Black Swan Component tests
# ---------------------------------------------------------------------------

class TestBlackSwanPropagationForecaster:
    def test_run_none(self):
        forecaster = BlackSwanPropagationForecaster()
        result = forecaster.run(None)
        assert result["event_type"] == ""
        assert result["origin_region"] == ""
        assert result["propagation_paths"] == []
        assert result["estimated_probability"] == 0.0
        assert result["impact_magnitude"] == 0.0
        assert result["cascade_depth"] == 0
        assert result["detection_lead_time_days"] == 0
        assert result["affected_systems"] == []
        assert len(result["forecast_hash"]) == 64

    def test_run_with_data(self):
        forecaster = BlackSwanPropagationForecaster()
        result = forecaster.run({
            "event_type": "cyber_attack",
            "origin_region": "NA-East",
            "propagation_paths": ["path1", "path2"],
            "estimated_probability": 0.15,
            "impact_magnitude": 0.9,
            "cascade_depth": 4,
            "detection_lead_time_days": 7,
            "affected_systems": ["Finance", "Energy"],
        })
        assert result["event_type"] == "cyber_attack"
        assert result["estimated_probability"] == 0.15
        assert result["impact_magnitude"] == 0.9
        assert len(result["forecast_hash"]) == 64

    def test_to_schema(self):
        forecaster = BlackSwanPropagationForecaster()
        result = forecaster.run({"event_type": "Test", "impact_magnitude": 0.5})
        schema = forecaster.to_schema(result)
        assert isinstance(schema, BlackSwanPropagationForecast)
        assert schema.event_type == "Test"
        assert schema.forecast_hash == result["forecast_hash"]

    def test_clamping(self):
        forecaster = BlackSwanPropagationForecaster()
        result = forecaster.run({
            "estimated_probability": 1.5,
            "impact_magnitude": -0.5,
        })
        assert result["estimated_probability"] == 1.0
        assert result["impact_magnitude"] == 0.0

    def test_hash_deterministic(self):
        forecaster = BlackSwanPropagationForecaster()
        r1 = forecaster.run({"event_type": "Test", "impact_magnitude": 0.5})
        r2 = forecaster.run({"event_type": "Test", "impact_magnitude": 0.5})
        assert r1["forecast_hash"] == r2["forecast_hash"]


# ---------------------------------------------------------------------------
# Cascading Failure Component tests
# ---------------------------------------------------------------------------

class TestGlobalCascadingFailureModeler:
    def test_run_none(self):
        modeler = GlobalCascadingFailureModeler()
        result = modeler.run(None)
        assert result["trigger_node"] == ""
        assert result["cascade_path_nodes"] == []
        assert result["failure_propagation_speed"] == 0.0
        assert result["containment_effectiveness"] == 0.0
        assert result["systemic_risk_score"] == 0.0
        assert result["recovery_time_estimate_days"] == 0
        assert result["critical_dependencies"] == []
        assert len(result["model_hash"]) == 64

    def test_run_with_data(self):
        modeler = GlobalCascadingFailureModeler()
        result = modeler.run({
            "trigger_node": "Node-A",
            "cascade_path_nodes": ["Node-B", "Node-C"],
            "failure_propagation_speed": 0.8,
            "containment_effectiveness": 0.3,
            "recovery_time_estimate_days": 45,
            "critical_dependencies": ["Power", "Water"],
        })
        assert result["trigger_node"] == "Node-A"
        assert result["failure_propagation_speed"] == 0.8
        assert result["containment_effectiveness"] == 0.3
        assert result["systemic_risk_score"] > 0
        assert len(result["model_hash"]) == 64

    def test_to_schema(self):
        modeler = GlobalCascadingFailureModeler()
        result = modeler.run({"trigger_node": "Node-X", "failure_propagation_speed": 0.5})
        schema = modeler.to_schema(result)
        assert isinstance(schema, GlobalCascadingFailureModel)
        assert schema.trigger_node == "Node-X"
        assert schema.model_hash == result["model_hash"]

    def test_clamping(self):
        modeler = GlobalCascadingFailureModeler()
        result = modeler.run({
            "failure_propagation_speed": 1.5,
            "containment_effectiveness": -0.5,
        })
        assert result["failure_propagation_speed"] == 1.0
        assert result["containment_effectiveness"] == 0.0


# ---------------------------------------------------------------------------
# Stability Index Component tests
# ---------------------------------------------------------------------------

class TestCivilizationalStabilityIndexCalculator:
    def test_run_none(self):
        calc = CivilizationalStabilityIndexCalculator()
        result = calc.run(None)
        assert result["civilization_identifier"] == ""
        assert result["political_stability"] == 0.0
        assert result["economic_stability"] == 0.0
        assert result["social_cohesion"] == 0.0
        assert result["institutional_resilience"] == 0.0
        assert result["environmental_stress"] == 0.0
        assert result["composite_stability_index"] >= 0
        assert len(result["stability_hash"]) == 64

    def test_run_with_data(self):
        calc = CivilizationalStabilityIndexCalculator()
        result = calc.run({
            "civilization_identifier": "Civ-A",
            "political_stability": 0.8,
            "economic_stability": 0.7,
            "social_cohesion": 0.6,
            "institutional_resilience": 0.9,
            "environmental_stress": 0.2,
        })
        assert result["civilization_identifier"] == "Civ-A"
        assert result["political_stability"] == 0.8
        assert result["composite_stability_index"] > 0
        assert len(result["stability_hash"]) == 64

    def test_to_schema(self):
        calc = CivilizationalStabilityIndexCalculator()
        result = calc.run({"civilization_identifier": "Civ-B"})
        schema = calc.to_schema(result)
        assert isinstance(schema, CivilizationalStabilityIndex)
        assert schema.civilization_identifier == "Civ-B"
        assert schema.stability_hash == result["stability_hash"]

    def test_clamping(self):
        calc = CivilizationalStabilityIndexCalculator()
        result = calc.run({
            "political_stability": 1.5,
            "environmental_stress": -0.5,
        })
        assert result["political_stability"] == 1.0
        assert result["environmental_stress"] == 0.0


# ---------------------------------------------------------------------------
# Trans-Generational Component tests
# ---------------------------------------------------------------------------

class TestTransGenerationalGovernanceContinuityTracker:
    def test_run_none(self):
        tracker = TransGenerationalGovernanceContinuityTracker()
        result = tracker.run(None)
        assert result["governance_lineage"] == []
        assert result["generation_count"] == 0
        assert result["continuity_score"] == 0.0
        assert result["policy_preservation_rate"] == 0.0
        assert result["institutional_memory_depth_years"] == 0
        assert result["succession_stability"] == 0.0
        assert result["constitutional_amendments_preserved"] == 0
        assert len(result["continuity_hash"]) == 64

    def test_run_with_data(self):
        tracker = TransGenerationalGovernanceContinuityTracker()
        result = tracker.run({
            "governance_lineage": ["Gen1", "Gen2"],
            "generation_count": 2,
            "continuity_score": 0.85,
            "policy_preservation_rate": 0.9,
            "institutional_memory_depth_years": 150,
            "succession_stability": 0.7,
            "constitutional_amendments_preserved": 8,
        })
        assert result["governance_lineage"] == ["Gen1", "Gen2"]
        assert result["continuity_score"] == 0.85
        assert result["constitutional_amendments_preserved"] == 8
        assert len(result["continuity_hash"]) == 64

    def test_to_schema(self):
        tracker = TransGenerationalGovernanceContinuityTracker()
        result = tracker.run({"generation_count": 3, "continuity_score": 0.5})
        schema = tracker.to_schema(result)
        assert isinstance(schema, TransGenerationalGovernanceContinuity)
        assert schema.generation_count == 3
        assert schema.continuity_hash == result["continuity_hash"]

    def test_clamping(self):
        tracker = TransGenerationalGovernanceContinuityTracker()
        result = tracker.run({
            "continuity_score": 1.5,
            "policy_preservation_rate": -0.5,
            "succession_stability": 2.0,
        })
        assert result["continuity_score"] == 1.0
        assert result["policy_preservation_rate"] == 0.0
        assert result["succession_stability"] == 1.0


# ---------------------------------------------------------------------------
# Infrastructure Stress Component tests
# ---------------------------------------------------------------------------

class TestCriticalInfrastructureStressTestEngine:
    def test_run_none(self):
        engine = CriticalInfrastructureStressTestEngine()
        result = engine.run(None)
        assert result["infrastructure_type"] == ""
        assert result["stress_scenario"] == ""
        assert result["failure_threshold"] == 0.0
        assert result["current_stress_level"] == 0.0
        assert result["redundancy_available"] is False
        assert result["time_to_failure_hours"] == 0
        assert result["cascading_impact_score"] == 0.0
        assert len(result["stress_test_hash"]) == 64

    def test_run_with_data(self):
        engine = CriticalInfrastructureStressTestEngine()
        result = engine.run({
            "infrastructure_type": "Water Supply",
            "stress_scenario": "Drought Level 4",
            "failure_threshold": 0.75,
            "current_stress_level": 0.6,
            "redundancy_available": True,
            "time_to_failure_hours": 48,
            "cascading_impact_score": 0.5,
        })
        assert result["infrastructure_type"] == "Water Supply"
        assert result["redundancy_available"] is True
        assert result["current_stress_level"] == 0.6
        assert len(result["stress_test_hash"]) == 64

    def test_to_schema(self):
        engine = CriticalInfrastructureStressTestEngine()
        result = engine.run({"infrastructure_type": "Grid", "current_stress_level": 0.3})
        schema = engine.to_schema(result)
        assert isinstance(schema, CriticalInfrastructureStressTest)
        assert schema.infrastructure_type == "Grid"
        assert schema.stress_test_hash == result["stress_test_hash"]

    def test_clamping(self):
        engine = CriticalInfrastructureStressTestEngine()
        result = engine.run({
            "failure_threshold": 1.5,
            "current_stress_level": -0.5,
            "cascading_impact_score": 2.0,
        })
        assert result["failure_threshold"] == 1.0
        assert result["current_stress_level"] == 0.0
        assert result["cascading_impact_score"] == 1.0


# ---------------------------------------------------------------------------
# Early Warning Component tests
# ---------------------------------------------------------------------------

class TestSocietalCollapseEarlyWarningSystem:
    def test_run_none(self):
        system = SocietalCollapseEarlyWarningSystem()
        result = system.run(None)
        assert result["monitored_indicators"] == []
        assert result["warning_level"] == "GREEN"
        assert result["composite_risk_score"] == 0.0
        assert result["leading_indicator_values"] == {}
        assert result["false_positive_rate"] == 0.0
        assert result["time_to_critical_horizon_months"] == 0
        assert result["recommended_actions"] == []
        assert len(result["warning_hash"]) == 64

    def test_run_with_data(self):
        system = SocietalCollapseEarlyWarningSystem()
        result = system.run({
            "monitored_indicators": ["indicator1", "indicator2"],
            "warning_level": "RED",
            "composite_risk_score": 0.8,
            "leading_indicator_values": {"indicator1": 0.7, "indicator2": 0.9},
            "false_positive_rate": 0.02,
            "time_to_critical_horizon_months": 3,
            "recommended_actions": ["Action 1", "Action 2"],
        })
        assert result["warning_level"] == "RED"
        assert result["composite_risk_score"] == 0.8
        assert result["leading_indicator_values"] == {"indicator1": 0.7, "indicator2": 0.9}
        assert len(result["warning_hash"]) == 64

    def test_to_schema(self):
        system = SocietalCollapseEarlyWarningSystem()
        result = system.run({"warning_level": "YELLOW", "composite_risk_score": 0.3})
        schema = system.to_schema(result)
        assert isinstance(schema, SocietalCollapseEarlyWarning)
        assert schema.warning_level == "YELLOW"
        assert schema.warning_hash == result["warning_hash"]

    def test_clamping(self):
        system = SocietalCollapseEarlyWarningSystem()
        result = system.run({
            "composite_risk_score": 1.5,
            "false_positive_rate": -0.5,
        })
        assert result["composite_risk_score"] == 1.0
        assert result["false_positive_rate"] == 0.0


# ---------------------------------------------------------------------------
# Engine integration tests
# ---------------------------------------------------------------------------

class TestCivilizationResilienceEngine:
    def setup_method(self):
        CivilizationResilienceEngine.reset_instance()

    def teardown_method(self):
        CivilizationResilienceEngine.reset_instance()

    def test_singleton(self):
        e1 = CivilizationResilienceEngine.get_instance()
        e2 = CivilizationResilienceEngine.get_instance()
        assert e1 is e2

    def test_singleton_reset(self):
        e1 = CivilizationResilienceEngine.get_instance()
        CivilizationResilienceEngine.reset_instance()
        e2 = CivilizationResilienceEngine.get_instance()
        assert e1 is not e2

    def test_assess_empty_data(self):
        engine = CivilizationResilienceEngine.get_instance()
        report = engine.assess({})
        assert isinstance(report, CivilizationResilienceReport)
        assert report.report_id.startswith(f"{PREFIX}-")
        assert report.long_cycle is not None
        assert report.black_swan is not None
        assert report.cascading_failure is not None
        assert report.stability_index is not None
        assert report.trans_generational is not None
        assert report.infrastructure_stress is not None
        assert report.early_warning is not None
        assert 0.0 <= report.overall_resilience_score <= 1.0
        assert len(report.summary) > 0

    def test_assess_none_data(self):
        engine = CivilizationResilienceEngine.get_instance()
        report = engine.assess(None)
        assert isinstance(report, CivilizationResilienceReport)
        assert report.long_cycle is not None
        assert report.black_swan is not None
        assert report.cascading_failure is not None
        assert report.stability_index is not None
        assert report.trans_generational is not None
        assert report.infrastructure_stress is not None
        assert report.early_warning is not None

    def test_assess_with_data(self):
        engine = CivilizationResilienceEngine.get_instance()
        data = {
            "long_cycle_data": {
                "system_identifier": "TestSys",
                "adaptive_capacity": 0.8,
                "absorptive_capacity": 0.6,
                "restorative_capacity": 0.7,
            },
            "black_swan_data": {
                "event_type": "Test Event",
                "impact_magnitude": 0.2,
            },
            "cascading_failure_data": {
                "trigger_node": "Node-1",
                "containment_effectiveness": 0.9,
            },
            "stability_index_data": {
                "civilization_identifier": "Civ-1",
                "political_stability": 0.8,
                "economic_stability": 0.7,
                "social_cohesion": 0.6,
                "institutional_resilience": 0.9,
                "environmental_stress": 0.2,
            },
            "trans_generational_data": {
                "continuity_score": 0.85,
            },
            "infrastructure_stress_data": {
                "infrastructure_type": "Grid",
                "current_stress_level": 0.1,
            },
            "early_warning_data": {
                "warning_level": "GREEN",
                "composite_risk_score": 0.05,
            },
        }
        report = engine.assess(data)
        assert report.long_cycle is not None
        assert report.long_cycle.system_identifier == "TestSys"
        assert report.long_cycle.long_cycle_resilience_index > 0
        assert report.black_swan.impact_magnitude == 0.2
        assert report.cascading_failure.containment_effectiveness == 0.9
        assert report.stability_index.civilization_identifier == "Civ-1"
        assert report.trans_generational.continuity_score == 0.85
        assert report.infrastructure_stress.current_stress_level == 0.1
        assert report.early_warning.warning_level == "GREEN"
        assert report.overall_resilience_score > 0
        assert len(report.summary) > 0

    def test_report_id_format(self):
        engine = CivilizationResilienceEngine.get_instance()
        report = engine.assess({})
        assert report.report_id.startswith(f"{PREFIX}-")
        # Format: CVR-YYYYMMDD-HHMMSS-hex8
        parts = report.report_id.split("-")
        assert len(parts) == 4
        assert parts[0] == PREFIX

    def test_overall_score_bounded(self):
        engine = CivilizationResilienceEngine.get_instance()
        report = engine.assess({})
        assert 0.0 <= report.overall_resilience_score <= 1.0


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestCivilizationResilienceReporter:
    def setup_method(self):
        CivilizationResilienceEngine.reset_instance()
        self.engine = CivilizationResilienceEngine.get_instance()
        self.report = self.engine.assess({
            "long_cycle_data": {
                "system_identifier": "ReportSys",
                "adaptive_capacity": 0.7,
                "absorptive_capacity": 0.5,
                "restorative_capacity": 0.6,
            },
            "black_swan_data": {
                "event_type": "Earthquake",
                "impact_magnitude": 0.3,
            },
            "cascading_failure_data": {
                "trigger_node": "Main-Grid",
                "containment_effectiveness": 0.6,
            },
            "stability_index_data": {
                "civilization_identifier": "TestCiv",
                "political_stability": 0.8,
                "economic_stability": 0.7,
                "social_cohesion": 0.6,
                "institutional_resilience": 0.5,
                "environmental_stress": 0.4,
            },
            "trans_generational_data": {
                "continuity_score": 0.7,
                "generation_count": 3,
            },
            "infrastructure_stress_data": {
                "infrastructure_type": "Grid",
                "current_stress_level": 0.2,
                "redundancy_available": True,
            },
            "early_warning_data": {
                "warning_level": "YELLOW",
                "composite_risk_score": 0.3,
            },
        })

    def teardown_method(self):
        CivilizationResilienceEngine.reset_instance()

    def test_export_json(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationResilienceReporter(output_dir=tmpdir)
            path = reporter.export_json(self.report, "test_report.json")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == self.report.report_id
            assert data["overall_resilience_score"] == self.report.overall_resilience_score
            assert data["long_cycle"] is not None
            assert data["black_swan"] is not None
            assert data["cascading_failure"] is not None
            assert data["stability_index"] is not None
            assert data["trans_generational"] is not None
            assert data["infrastructure_stress"] is not None
            assert data["early_warning"] is not None
            assert data["summary"] == self.report.summary

    def test_export_markdown(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationResilienceReporter(output_dir=tmpdir)
            path = reporter.export_markdown(self.report, "test_report.md")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "# Civilization Resilience Report" in content
            assert self.report.report_id in content
            assert "Long Cycle System Resilience" in content
            assert "Black Swan Propagation Forecast" in content
            assert "Global Cascading Failure Model" in content
            assert "Civilizational Stability Index" in content
            assert "Trans-Generational Governance Continuity" in content
            assert "Critical Infrastructure Stress Test" in content
            assert "Societal Collapse Early Warning" in content

    def test_export_html(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationResilienceReporter(output_dir=tmpdir)
            path = reporter.export_html(self.report, "test_report.html")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert str(self.report.report_id) in content
            assert "Civilization Resilience Report" in content

    def test_export_grafana(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationResilienceReporter(output_dir=tmpdir)
            path = reporter.export_grafana(self.report, "test_grafana.json")
            assert os.path.isfile(path)
            with open(path, "r", encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
            assert "title" in data["dashboard"]
            assert len(data["dashboard"]["panels"]) >= 1
            panel = data["dashboard"]["panels"][0]
            assert panel["type"] == "gauge"
            assert panel["max"] == 100

    def test_reporter_custom_filename(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CivilizationResilienceReporter(output_dir=tmpdir)
            path = reporter.export_json(self.report, "custom_name.json")
            assert os.path.basename(path) == "custom_name.json"
