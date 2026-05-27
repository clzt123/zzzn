"""tests/unit/test_planetary_supply.py — tests for planetary supply network"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
import tempfile
import threading
from datetime import datetime

import pytest

from planetary.supply_network.schemas import (
    PREFIX,
    GeopoliticalShockPropagation,
    RegionalRiskCorrelation,
    GlobalInventoryDynamicBalance,
    MultiContinentFederationOptimization,
    SupplyChainCognitiveGraph,
    TradeRouteDisruptionModel,
    ResourceScarcityProjection,
    PlanetarySupplyNetworkReport,
)
from planetary.supply_network.geopolitical_shock import (
    GeopoliticalShockPropagationModeler,
)
from planetary.supply_network.regional_risk import RegionalRiskCorrelationEngine
from planetary.supply_network.inventory_balance import (
    GlobalInventoryDynamicBalanceOptimizer,
)
from planetary.supply_network.federation_optimizer import (
    MultiContinentFederationOptimizer,
)
from planetary.supply_network.cognitive_graph import SupplyChainCognitiveGraphBuilder
from planetary.supply_network.trade_route import TradeRouteDisruptionModeler
from planetary.supply_network.resource_scarcity import ResourceScarcityProjectionEngine
from planetary.supply_network.engine import PlanetarySupplyNetworkEngine
from planetary.supply_network.reporter import PlanetarySupplyNetworkReporter


# ---------------------------------------------------------------------------
# Schema Default Tests
# ---------------------------------------------------------------------------


class TestGeopoliticalShockPropagationDefaults:
    def test_default_values(self):
        s = GeopoliticalShockPropagation()
        assert s.shock_propagation_id.startswith("PSN-GS-")
        assert s.source_region == ""
        assert s.affected_regions == []
        assert s.propagation_speed == 0.0
        assert s.disruption_magnitude == 0.0
        assert s.cascading_depth == 0
        assert s.trade_route_impact_pct == 0.0
        assert s.recovery_timeline_days == 0
        assert s.confidence_interval_lower == 0.0
        assert s.confidence_interval_upper == 0.0
        assert s.shock_hash == ""

    def test_id_format(self):
        s = GeopoliticalShockPropagation()
        parts = s.shock_propagation_id.split("-")
        assert parts[0] == "PSN"
        assert parts[1] == "GS"

    def test_version(self):
        s = GeopoliticalShockPropagation()
        assert s.__version__ == "1.0.0"


class TestRegionalRiskCorrelationDefaults:
    def test_default_values(self):
        s = RegionalRiskCorrelation()
        assert s.correlation_id.startswith("PSN-RR-")
        assert s.region_a == ""
        assert s.region_b == ""
        assert s.correlation_coefficient == 0.0
        assert s.shared_supply_nodes == []
        assert s.risk_transmission_lag_days == 0
        assert s.statistical_significance_p_value == 0.0
        assert s.correlation_confidence == 0.0
        assert s.correlation_hash == ""

    def test_id_format(self):
        s = RegionalRiskCorrelation()
        assert "PSN-RR-" in s.correlation_id

    def test_version(self):
        s = RegionalRiskCorrelation()
        assert s.__version__ == "1.0.0"


class TestGlobalInventoryDynamicBalanceDefaults:
    def test_default_values(self):
        s = GlobalInventoryDynamicBalance()
        assert s.balance_id.startswith("PSN-GI-")
        assert s.inventory_nodes == []
        assert s.current_balance_score == 0.0
        assert s.optimal_reallocation_plan == []
        assert s.stockout_risk_pct == 0.0
        assert s.surplus_regions == []
        assert s.deficit_regions == []
        assert s.rebalancing_cost_estimate == 0.0
        assert s.balance_hash == ""

    def test_id_format(self):
        s = GlobalInventoryDynamicBalance()
        assert "PSN-GI-" in s.balance_id


class TestMultiContinentFederationOptimizationDefaults:
    def test_default_values(self):
        s = MultiContinentFederationOptimization()
        assert s.federation_id.startswith("PSN-MF-")
        assert s.participating_continents == []
        assert s.optimization_objective == ""
        assert s.current_efficiency == 0.0
        assert s.optimized_efficiency == 0.0
        assert s.efficiency_gain_pct == 0.0
        assert s.trade_barrier_impact == 0.0
        assert s.federation_round == 0
        assert s.federation_hash == ""

    def test_id_format(self):
        s = MultiContinentFederationOptimization()
        assert "PSN-MF-" in s.federation_id


class TestSupplyChainCognitiveGraphDefaults:
    def test_default_values(self):
        s = SupplyChainCognitiveGraph()
        assert s.graph_id.startswith("PSN-CG-")
        assert s.nodes_count == 0
        assert s.edges_count == 0
        assert s.critical_paths == []
        assert s.bottleneck_nodes == []
        assert s.redundancy_score == 0.0
        assert s.resilience_index == 0.0
        assert s.graph_density == 0.0
        assert s.graph_hash == ""

    def test_id_format(self):
        s = SupplyChainCognitiveGraph()
        assert "PSN-CG-" in s.graph_id


class TestTradeRouteDisruptionModelDefaults:
    def test_default_values(self):
        s = TradeRouteDisruptionModel()
        assert s.model_id.startswith("PSN-TR-")
        assert s.route_identifier == ""
        assert s.disruption_probability == 0.0
        assert s.alternative_routes == []
        assert s.transit_time_increase_pct == 0.0
        assert s.cost_increase_pct == 0.0
        assert s.chokepoint_vulnerability_score == 0.0
        assert s.geopolitical_stability_index == 0.0
        assert s.model_hash == ""

    def test_id_format(self):
        s = TradeRouteDisruptionModel()
        assert "PSN-TR-" in s.model_id


class TestResourceScarcityProjectionDefaults:
    def test_default_values(self):
        s = ResourceScarcityProjection()
        assert s.projection_id.startswith("PSN-RS-")
        assert s.resource_type == ""
        assert s.current_availability_index == 0.0
        assert s.projected_scarcity_timeline_months == 0
        assert s.alternative_sources == []
        assert s.demand_growth_rate == 0.0
        assert s.supply_elasticity == 0.0
        assert s.sustainability_score == 0.0
        assert s.projection_hash == ""

    def test_id_format(self):
        s = ResourceScarcityProjection()
        assert "PSN-RS-" in s.projection_id


class TestPlanetarySupplyNetworkReportDefaults:
    def test_default_values(self):
        s = PlanetarySupplyNetworkReport()
        assert s.report_id == ""
        assert isinstance(s.generated_at, datetime)
        assert s.geopolitical_shock is None
        assert s.regional_risk is None
        assert s.inventory_balance is None
        assert s.federation is None
        assert s.cognitive_graph is None
        assert s.trade_route is None
        assert s.resource_scarcity is None
        assert s.overall_planetary_supply_score == 0.0
        assert s.summary == ""


# ---------------------------------------------------------------------------
# Schema Custom Values Tests
# ---------------------------------------------------------------------------


class TestSchemaCustomValues:
    def test_geopolitical_shock_custom(self):
        s = GeopoliticalShockPropagation(
            source_region="Asia-Pacific",
            propagation_speed=0.75,
            disruption_magnitude=0.6,
            cascading_depth=3,
            affected_regions=["RegionA", "RegionB"],
            shock_hash="abc123",
        )
        assert s.source_region == "Asia-Pacific"
        assert s.propagation_speed == 0.75
        assert s.disruption_magnitude == 0.6
        assert s.cascading_depth == 3
        assert len(s.affected_regions) == 2
        assert s.shock_hash == "abc123"

    def test_regional_risk_custom(self):
        s = RegionalRiskCorrelation(
            region_a="North America",
            region_b="Europe",
            correlation_coefficient=0.85,
            correlation_confidence=0.9,
            shared_supply_nodes=["N1", "N2"],
        )
        assert s.region_a == "North America"
        assert s.region_b == "Europe"
        assert s.correlation_coefficient == 0.85
        assert s.correlation_confidence == 0.9
        assert len(s.shared_supply_nodes) == 2

    def test_inventory_balance_custom(self):
        s = GlobalInventoryDynamicBalance(
            current_balance_score=0.65,
            stockout_risk_pct=0.15,
            inventory_nodes=["WH1", "WH2"],
            surplus_regions=["Asia"],
            deficit_regions=["Africa"],
            rebalancing_cost_estimate=50000.0,
        )
        assert s.current_balance_score == 0.65
        assert s.stockout_risk_pct == 0.15
        assert len(s.inventory_nodes) == 2
        assert "Asia" in s.surplus_regions
        assert "Africa" in s.deficit_regions
        assert s.rebalancing_cost_estimate == 50000.0


# ---------------------------------------------------------------------------
# Component run(None) Tests
# ---------------------------------------------------------------------------


class TestComponentRunNone:
    def test_geopolitical_shock_none(self):
        a = GeopoliticalShockPropagationModeler()
        r = a.run(None)
        assert r["source_region"] == ""
        assert r["propagation_speed"] == 0.0
        assert r["disruption_magnitude"] == 0.0
        assert r["cascading_depth"] == 0
        assert r["affected_regions"] == []
        assert r["recovery_timeline_days"] == 0
        assert len(r["shock_hash"]) == 64

    def test_regional_risk_none(self):
        a = RegionalRiskCorrelationEngine()
        r = a.run(None)
        assert r["region_a"] == ""
        assert r["region_b"] == ""
        assert r["correlation_coefficient"] == 0.0
        assert r["correlation_confidence"] == 0.0
        assert r["shared_supply_nodes"] == []
        assert len(r["correlation_hash"]) == 64

    def test_inventory_balance_none(self):
        a = GlobalInventoryDynamicBalanceOptimizer()
        r = a.run(None)
        assert r["inventory_nodes"] == []
        assert r["current_balance_score"] == 0.0
        assert r["stockout_risk_pct"] == 0.0
        assert r["surplus_regions"] == []
        assert r["deficit_regions"] == []
        assert r["rebalancing_cost_estimate"] == 0.0
        assert len(r["balance_hash"]) == 64

    def test_federation_optimizer_none(self):
        a = MultiContinentFederationOptimizer()
        r = a.run(None)
        assert r["participating_continents"] == []
        assert r["optimization_objective"] == ""
        assert r["current_efficiency"] == 0.0
        assert r["optimized_efficiency"] == 0.0
        assert r["efficiency_gain_pct"] == 0.0
        assert r["trade_barrier_impact"] == 0.0
        assert r["federation_round"] == 0
        assert len(r["federation_hash"]) == 64

    def test_cognitive_graph_none(self):
        a = SupplyChainCognitiveGraphBuilder()
        r = a.run(None)
        assert r["nodes_count"] == 0
        assert r["edges_count"] == 0
        assert r["critical_paths"] == []
        assert r["bottleneck_nodes"] == []
        assert r["redundancy_score"] == 0.0
        assert r["resilience_index"] == 0.0
        assert r["graph_density"] == 0.0
        assert len(r["graph_hash"]) == 64

    def test_trade_route_none(self):
        a = TradeRouteDisruptionModeler()
        r = a.run(None)
        assert r["route_identifier"] == ""
        assert r["disruption_probability"] == 0.0
        assert r["alternative_routes"] == []
        assert r["transit_time_increase_pct"] == 0.0
        assert r["cost_increase_pct"] == 0.0
        assert r["chokepoint_vulnerability_score"] == 0.0
        assert r["geopolitical_stability_index"] == 0.0
        assert len(r["model_hash"]) == 64

    def test_resource_scarcity_none(self):
        a = ResourceScarcityProjectionEngine()
        r = a.run(None)
        assert r["resource_type"] == ""
        assert r["current_availability_index"] == 0.0
        assert r["projected_scarcity_timeline_months"] == 0
        assert r["alternative_sources"] == []
        assert r["demand_growth_rate"] == 0.0
        assert r["supply_elasticity"] == 0.0
        assert r["sustainability_score"] == 0.0
        assert len(r["projection_hash"]) == 64


# ---------------------------------------------------------------------------
# Component run(custom_data) Tests
# ---------------------------------------------------------------------------


class TestComponentRunCustom:
    def test_geopolitical_shock_custom(self):
        a = GeopoliticalShockPropagationModeler()
        r = a.run({
            "source_region": "Europe",
            "propagation_speed": 0.5,
            "disruption_magnitude": 0.3,
            "affected_regions": ["R1", "R2"],
            "cascading_depth": 2,
        })
        assert r["source_region"] == "Europe"
        assert r["propagation_speed"] == 0.5
        assert r["disruption_magnitude"] == 0.3
        assert r["affected_regions"] == ["R1", "R2"]
        assert r["cascading_depth"] == 2
        assert len(r["shock_hash"]) == 64

    def test_regional_risk_custom(self):
        a = RegionalRiskCorrelationEngine()
        r = a.run({
            "region_a": "Asia",
            "region_b": "Europe",
            "correlation_coefficient": 0.7,
            "correlation_confidence": 0.85,
            "shared_supply_nodes": ["N1"],
        })
        assert r["region_a"] == "Asia"
        assert r["region_b"] == "Europe"
        assert r["correlation_coefficient"] == 0.7
        assert r["correlation_confidence"] == 0.85
        assert r["shared_supply_nodes"] == ["N1"]

    def test_inventory_balance_custom(self):
        a = GlobalInventoryDynamicBalanceOptimizer()
        r = a.run({
            "current_balance_score": 0.9,
            "stockout_risk_pct": 0.05,
            "inventory_nodes": ["A", "B"],
            "rebalancing_cost_estimate": 10000.0,
        })
        assert r["current_balance_score"] == 0.9
        assert r["stockout_risk_pct"] == 0.05
        assert r["inventory_nodes"] == ["A", "B"]
        assert r["rebalancing_cost_estimate"] == 10000.0

    def test_federation_custom(self):
        a = MultiContinentFederationOptimizer()
        r = a.run({
            "optimization_objective": "cost_minimization",
            "current_efficiency": 0.6,
            "optimized_efficiency": 0.85,
            "efficiency_gain_pct": 0.25,
            "participating_continents": ["Asia", "Europe"],
        })
        assert r["optimization_objective"] == "cost_minimization"
        assert r["current_efficiency"] == 0.6
        assert r["optimized_efficiency"] == 0.85
        assert r["efficiency_gain_pct"] == 0.25

    def test_cognitive_graph_custom(self):
        a = SupplyChainCognitiveGraphBuilder()
        r = a.run({
            "nodes_count": 100,
            "edges_count": 250,
            "redundancy_score": 0.7,
            "resilience_index": 0.8,
            "bottleneck_nodes": ["BN1", "BN2"],
        })
        assert r["nodes_count"] == 100
        assert r["edges_count"] == 250
        assert r["redundancy_score"] == 0.7
        assert r["resilience_index"] == 0.8
        assert r["bottleneck_nodes"] == ["BN1", "BN2"]

    def test_trade_route_custom(self):
        a = TradeRouteDisruptionModeler()
        r = a.run({
            "route_identifier": "Suez-Asia",
            "disruption_probability": 0.25,
            "chokepoint_vulnerability_score": 0.7,
            "geopolitical_stability_index": 0.5,
        })
        assert r["route_identifier"] == "Suez-Asia"
        assert r["disruption_probability"] == 0.25
        assert r["chokepoint_vulnerability_score"] == 0.7
        assert r["geopolitical_stability_index"] == 0.5

    def test_resource_scarcity_custom(self):
        a = ResourceScarcityProjectionEngine()
        r = a.run({
            "resource_type": "rare_earth_metals",
            "current_availability_index": 0.6,
            "demand_growth_rate": 0.15,
            "supply_elasticity": 0.3,
            "sustainability_score": 0.4,
        })
        assert r["resource_type"] == "rare_earth_metals"
        assert r["current_availability_index"] == 0.6
        assert r["demand_growth_rate"] == 0.15
        assert r["supply_elasticity"] == 0.3
        assert r["sustainability_score"] == 0.4


# ---------------------------------------------------------------------------
# Component to_schema() Tests
# ---------------------------------------------------------------------------


class TestComponentToSchema:
    def test_geopolitical_to_schema(self):
        a = GeopoliticalShockPropagationModeler()
        r = a.run({"source_region": "test", "disruption_magnitude": 0.5})
        s = a.to_schema(r)
        assert isinstance(s, GeopoliticalShockPropagation)
        assert s.source_region == "test"
        assert s.disruption_magnitude == 0.5

    def test_regional_risk_to_schema(self):
        a = RegionalRiskCorrelationEngine()
        r = a.run({"region_a": "NA", "correlation_confidence": 0.9})
        s = a.to_schema(r)
        assert isinstance(s, RegionalRiskCorrelation)
        assert s.region_a == "NA"
        assert s.correlation_confidence == 0.9

    def test_inventory_balance_to_schema(self):
        a = GlobalInventoryDynamicBalanceOptimizer()
        r = a.run({"current_balance_score": 0.75, "stockout_risk_pct": 0.1})
        s = a.to_schema(r)
        assert isinstance(s, GlobalInventoryDynamicBalance)
        assert s.current_balance_score == 0.75
        assert s.stockout_risk_pct == 0.1

    def test_federation_to_schema(self):
        a = MultiContinentFederationOptimizer()
        r = a.run({"optimization_objective": "test_obj"})
        s = a.to_schema(r)
        assert isinstance(s, MultiContinentFederationOptimization)
        assert s.optimization_objective == "test_obj"

    def test_cognitive_graph_to_schema(self):
        a = SupplyChainCognitiveGraphBuilder()
        r = a.run({"nodes_count": 50})
        s = a.to_schema(r)
        assert isinstance(s, SupplyChainCognitiveGraph)
        assert s.nodes_count == 50

    def test_trade_route_to_schema(self):
        a = TradeRouteDisruptionModeler()
        r = a.run({"route_identifier": "Pacific"})
        s = a.to_schema(r)
        assert isinstance(s, TradeRouteDisruptionModel)
        assert s.route_identifier == "Pacific"

    def test_resource_scarcity_to_schema(self):
        a = ResourceScarcityProjectionEngine()
        r = a.run({"resource_type": "water"})
        s = a.to_schema(r)
        assert isinstance(s, ResourceScarcityProjection)
        assert s.resource_type == "water"


# ---------------------------------------------------------------------------
# Component Clamping Tests
# ---------------------------------------------------------------------------


class TestComponentClamping:
    def test_geopolitical_speed_clamped_high(self):
        a = GeopoliticalShockPropagationModeler()
        r = a.run({"propagation_speed": 1.5})
        assert r["propagation_speed"] == 1.0

    def test_geopolitical_speed_clamped_low(self):
        a = GeopoliticalShockPropagationModeler()
        r = a.run({"propagation_speed": -0.5})
        assert r["propagation_speed"] == 0.0

    def test_disruption_magnitude_clamped(self):
        a = GeopoliticalShockPropagationModeler()
        r = a.run({"disruption_magnitude": 2.0})
        assert r["disruption_magnitude"] == 1.0

    def test_correlation_coefficient_clamped(self):
        a = RegionalRiskCorrelationEngine()
        r = a.run({"correlation_coefficient": 1.5})
        assert r["correlation_coefficient"] == 1.0
        r2 = a.run({"correlation_coefficient": -1.5})
        assert r2["correlation_coefficient"] == -1.0

    def test_balance_score_clamped(self):
        a = GlobalInventoryDynamicBalanceOptimizer()
        r = a.run({"current_balance_score": 1.5})
        assert r["current_balance_score"] == 1.0

    def test_negative_nodes_clamped(self):
        a = SupplyChainCognitiveGraphBuilder()
        r = a.run({"nodes_count": -5})
        assert r["nodes_count"] == 0

    def test_resource_availability_clamped(self):
        a = ResourceScarcityProjectionEngine()
        r = a.run({"current_availability_index": -0.3})
        assert r["current_availability_index"] == 0.0


# ---------------------------------------------------------------------------
# Engine Singleton Tests
# ---------------------------------------------------------------------------


class TestEngineSingleton:
    def test_get_instance(self):
        PlanetarySupplyNetworkEngine.reset_instance()
        e1 = PlanetarySupplyNetworkEngine.get_instance()
        e2 = PlanetarySupplyNetworkEngine.get_instance()
        assert e1 is e2

    def test_reset(self):
        PlanetarySupplyNetworkEngine.reset_instance()
        e1 = PlanetarySupplyNetworkEngine.get_instance()
        PlanetarySupplyNetworkEngine.reset_instance()
        e2 = PlanetarySupplyNetworkEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self):
        PlanetarySupplyNetworkEngine.reset_instance()
        instances = []

        def get_instance():
            instances.append(PlanetarySupplyNetworkEngine.get_instance())

        threads = [threading.Thread(target=get_instance) for _ in range(10)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()
        first = instances[0]
        for inst in instances[1:]:
            assert inst is first


# ---------------------------------------------------------------------------
# Engine assess() Tests
# ---------------------------------------------------------------------------


class TestEngineAssess:
    def test_empty_assess(self):
        PlanetarySupplyNetworkEngine.reset_instance()
        engine = PlanetarySupplyNetworkEngine.get_instance()
        report = engine.assess(None)
        assert isinstance(report, PlanetarySupplyNetworkReport)
        assert report.geopolitical_shock is not None
        assert report.regional_risk is not None
        assert report.inventory_balance is not None
        assert report.federation is not None
        assert report.cognitive_graph is not None
        assert report.trade_route is not None
        assert report.resource_scarcity is not None
        assert 0.0 <= report.overall_planetary_supply_score <= 1.0

    def test_full_assess(self):
        PlanetarySupplyNetworkEngine.reset_instance()
        engine = PlanetarySupplyNetworkEngine.get_instance()
        data = {
            "geopolitical_shock": {
                "source_region": "Asia-Pacific",
                "propagation_speed": 0.5,
                "disruption_magnitude": 0.2,
                "affected_regions": ["Europe", "Americas"],
            },
            "regional_risk": {
                "region_a": "NA",
                "region_b": "EU",
                "correlation_confidence": 0.9,
            },
            "inventory_balance": {
                "current_balance_score": 0.85,
                "stockout_risk_pct": 0.1,
            },
            "federation": {
                "optimized_efficiency": 0.75,
            },
            "cognitive_graph": {
                "resilience_index": 0.7,
            },
            "trade_route": {
                "disruption_probability": 0.15,
            },
            "resource_scarcity": {
                "current_availability_index": 0.8,
            },
        }
        report = engine.assess(data)
        assert report.geopolitical_shock.source_region == "Asia-Pacific"
        assert report.geopolitical_shock.disruption_magnitude == 0.2
        assert report.regional_risk.correlation_confidence == 0.9
        assert report.inventory_balance.current_balance_score == 0.85
        assert report.federation.optimized_efficiency == 0.75
        assert report.cognitive_graph.resilience_index == 0.7
        assert report.trade_route.disruption_probability == 0.15
        assert report.resource_scarcity.current_availability_index == 0.8

    def test_report_id_format(self):
        PlanetarySupplyNetworkEngine.reset_instance()
        engine = PlanetarySupplyNetworkEngine.get_instance()
        report = engine.assess(None)
        assert report.report_id.startswith("PSN-")
        parts = report.report_id.split("-")
        assert parts[0] == "PSN"


# ---------------------------------------------------------------------------
# Determinism Tests
# ---------------------------------------------------------------------------


class TestDeterminism:
    def test_hash_determinism(self):
        PlanetarySupplyNetworkEngine.reset_instance()
        engine = PlanetarySupplyNetworkEngine.get_instance()
        data = {
            "geopolitical_shock": {
                "source_region": "fixed",
                "disruption_magnitude": 0.3,
                "propagation_speed": 0.5,
            },
            "regional_risk": {
                "region_a": "X",
                "region_b": "Y",
                "correlation_confidence": 0.8,
            },
            "inventory_balance": {
                "current_balance_score": 0.7,
            },
            "federation": {
                "optimized_efficiency": 0.6,
            },
            "cognitive_graph": {
                "resilience_index": 0.5,
            },
            "trade_route": {
                "disruption_probability": 0.2,
            },
            "resource_scarcity": {
                "current_availability_index": 0.4,
            },
        }
        report1 = engine.assess(data)
        report2 = engine.assess(data)
        assert report1.overall_planetary_supply_score == report2.overall_planetary_supply_score
        assert (
            report1.geopolitical_shock.shock_hash
            == report2.geopolitical_shock.shock_hash
        )
        assert (
            report1.regional_risk.correlation_hash
            == report2.regional_risk.correlation_hash
        )
        assert (
            report1.inventory_balance.balance_hash
            == report2.inventory_balance.balance_hash
        )
        assert (
            report1.federation.federation_hash
            == report2.federation.federation_hash
        )
        assert (
            report1.cognitive_graph.graph_hash
            == report2.cognitive_graph.graph_hash
        )
        assert (
            report1.trade_route.model_hash
            == report2.trade_route.model_hash
        )
        assert (
            report1.resource_scarcity.projection_hash
            == report2.resource_scarcity.projection_hash
        )

    def test_hash_changes_with_data(self):
        a = GeopoliticalShockPropagationModeler()
        r1 = a.run({"disruption_magnitude": 0.3})
        r2 = a.run({"disruption_magnitude": 0.7})
        assert r1["shock_hash"] != r2["shock_hash"]


# ---------------------------------------------------------------------------
# Reporter Tests
# ---------------------------------------------------------------------------


class TestReporter:
    @pytest.fixture(autouse=True)
    def setup(self):
        self.tmpdir = tempfile.mkdtemp()
        self.reporter = PlanetarySupplyNetworkReporter(self.tmpdir)
        PlanetarySupplyNetworkEngine.reset_instance()
        engine = PlanetarySupplyNetworkEngine.get_instance()
        self.report = engine.assess(None)
        yield
        shutil.rmtree(self.tmpdir, ignore_errors=True)

    def test_export_json(self):
        path = self.reporter.export_json(self.report)
        assert os.path.exists(path)
        with open(path, "r") as f:
            data = json.load(f)
        assert "report_id" in data
        assert "overall_planetary_supply_score" in data

    def test_export_markdown(self):
        path = self.reporter.export_markdown(self.report)
        assert os.path.exists(path)
        with open(path, "r") as f:
            content = f.read()
        assert "Planetary Supply Network Report" in content
        assert "Geopolitical Shock Propagation" in content
        assert "Regional Risk Correlation" in content

    def test_export_html(self):
        path = self.reporter.export_html(self.report)
        assert os.path.exists(path)
        with open(path, "r") as f:
            content = f.read()
        assert "<!DOCTYPE html>" in content
        assert "Planetary Supply Network Report" in content
        assert "Overall Score" in content

    def test_export_grafana(self):
        path = self.reporter.export_grafana(self.report)
        assert os.path.exists(path)
        with open(path, "r") as f:
            data = json.load(f)
        assert "dashboard" in data
        assert "title" in data["dashboard"]

    def test_grafana_dashboard_title(self):
        path = self.reporter.export_grafana(self.report)
        with open(path, "r") as f:
            data = json.load(f)
        assert data["dashboard"]["title"] == "Planetary Supply Network Dashboard"

    def test_grafana_panels(self):
        path = self.reporter.export_grafana(self.report)
        with open(path, "r") as f:
            data = json.load(f)
        panels = data["dashboard"]["panels"]
        assert len(panels) == 8
        titles = [p["title"] for p in panels]
        assert "Overall Planetary Supply Score" in titles
        assert "Disruption Magnitude" in titles
        assert "Correlation Confidence" in titles

    def test_grafana_values_range(self):
        path = self.reporter.export_grafana(self.report)
        with open(path, "r") as f:
            data = json.load(f)
        for panel in data["dashboard"]["panels"]:
            assert 0 <= panel["value"] <= 100
            assert panel["max"] == 100


# ---------------------------------------------------------------------------
# Prefix Tests
# ---------------------------------------------------------------------------


class TestPrefix:
    def test_prefix_value(self):
        assert PREFIX == "PSN"

    def test_all_ids_have_prefix(self):
        a = GeopoliticalShockPropagationModeler()
        r = a.run(None)
        assert r["shock_propagation_id"].startswith("PSN-GS-")

        b = RegionalRiskCorrelationEngine()
        r2 = b.run(None)
        assert r2["correlation_id"].startswith("PSN-RR-")

        c = GlobalInventoryDynamicBalanceOptimizer()
        r3 = c.run(None)
        assert r3["balance_id"].startswith("PSN-GI-")

        d = MultiContinentFederationOptimizer()
        r4 = d.run(None)
        assert r4["federation_id"].startswith("PSN-MF-")

        e = SupplyChainCognitiveGraphBuilder()
        r5 = e.run(None)
        assert r5["graph_id"].startswith("PSN-CG-")

        f = TradeRouteDisruptionModeler()
        r6 = f.run(None)
        assert r6["model_id"].startswith("PSN-TR-")

        g = ResourceScarcityProjectionEngine()
        r7 = g.run(None)
        assert r7["projection_id"].startswith("PSN-RS-")


# ---------------------------------------------------------------------------
# SHA-256 Hashing Tests
# ---------------------------------------------------------------------------


class TestSHA256Hashing:
    def test_shock_hash_is_sha256(self):
        a = GeopoliticalShockPropagationModeler()
        r = a.run({
            "source_region": "test",
            "disruption_magnitude": 0.5,
            "propagation_speed": 0.0,
        })
        raw = "test||0.0|0.5|0|0.0|0|0.0|0.0"
        expected = hashlib.sha256(raw.encode()).hexdigest()
        assert r["shock_hash"] == expected

    def test_regional_risk_hash_is_sha256(self):
        a = RegionalRiskCorrelationEngine()
        r = a.run({
            "region_a": "A",
            "region_b": "B",
            "correlation_coefficient": 0.5,
            "correlation_confidence": 0.8,
        })
        raw = "A|B|0.5||0|0.0|0.8"
        expected = hashlib.sha256(raw.encode()).hexdigest()
        assert r["correlation_hash"] == expected


# ---------------------------------------------------------------------------
# List Isolation Tests
# ---------------------------------------------------------------------------


class TestListIsolation:
    def test_affected_regions_isolation(self):
        data = {"affected_regions": ["R1", "R2"]}
        a = GeopoliticalShockPropagationModeler()
        r = a.run(data)
        data["affected_regions"].append("R3")
        assert r["affected_regions"] == ["R1", "R2"]

    def test_inventory_nodes_isolation(self):
        data = {"inventory_nodes": ["WH1"]}
        a = GlobalInventoryDynamicBalanceOptimizer()
        r = a.run(data)
        data["inventory_nodes"].append("WH2")
        assert r["inventory_nodes"] == ["WH1"]


# ---------------------------------------------------------------------------
# Overall Score Computation Tests
# ---------------------------------------------------------------------------


class TestOverallScore:
    def test_all_zeros_score(self):
        PlanetarySupplyNetworkEngine.reset_instance()
        engine = PlanetarySupplyNetworkEngine.get_instance()
        report = engine.assess(None)
        # With all defaults at zero, the score should be:
        # (1 - 0) + 0 + 0 + 0 + 0 + (1 - 0) + 0 = 2/7 = 0.2857
        assert report.overall_planetary_supply_score == round(2.0 / 7.0, 4)

    def test_all_perfect_score(self):
        PlanetarySupplyNetworkEngine.reset_instance()
        engine = PlanetarySupplyNetworkEngine.get_instance()
        data = {
            "geopolitical_shock": {"disruption_magnitude": 0.0},
            "regional_risk": {"correlation_confidence": 1.0},
            "inventory_balance": {"current_balance_score": 1.0},
            "federation": {"optimized_efficiency": 1.0},
            "cognitive_graph": {"resilience_index": 1.0},
            "trade_route": {"disruption_probability": 0.0},
            "resource_scarcity": {"current_availability_index": 1.0},
        }
        report = engine.assess(data)
        assert report.overall_planetary_supply_score == 1.0

    def test_score_in_range(self):
        PlanetarySupplyNetworkEngine.reset_instance()
        engine = PlanetarySupplyNetworkEngine.get_instance()
        data = {
            "geopolitical_shock": {"disruption_magnitude": 0.5},
            "regional_risk": {"correlation_confidence": 0.6},
            "inventory_balance": {"current_balance_score": 0.5},
            "federation": {"optimized_efficiency": 0.7},
            "cognitive_graph": {"resilience_index": 0.3},
            "trade_route": {"disruption_probability": 0.4},
            "resource_scarcity": {"current_availability_index": 0.8},
        }
        report = engine.assess(data)
        assert 0.0 <= report.overall_planetary_supply_score <= 1.0
        # Expected: (1-0.5)=0.5, 0.6, 0.5, 0.7, 0.3, (1-0.4)=0.6, 0.8
        expected = round((0.5 + 0.6 + 0.5 + 0.7 + 0.3 + 0.6 + 0.8) / 7.0, 4)
        assert report.overall_planetary_supply_score == expected
