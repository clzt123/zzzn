"""tests/unit/test_cognitive_fabric.py — tests for cross-domain intelligence fabric"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from cognitive.fabric.schemas import (
    MESIntelligence,
    RCAIntelligence,
    OperationalIntelligence,
    GovernanceIntelligence,
    ReliabilityIntelligence,
    FinancialIntelligence,
    SupplyChainIntelligence,
    CrossDomainFabricReport,
)
from cognitive.fabric.mes_fabric import MESIntelligenceFabric
from cognitive.fabric.rca_fabric import RCAIntelligenceFabric
from cognitive.fabric.ops_fabric import OperationalIntelligenceFabric
from cognitive.fabric.governance_fabric import GovernanceIntelligenceFabric
from cognitive.fabric.reliability_fabric import ReliabilityIntelligenceFabric
from cognitive.fabric.financial_fabric import FinancialIntelligenceFabric
from cognitive.fabric.supply_chain_fabric import SupplyChainIntelligenceFabric
from cognitive.fabric.engine import CrossDomainFabricEngine
from cognitive.fabric.reporter import CrossDomainFabricReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestFabricSchemas:
    def test_mes_defaults(self):
        m = MESIntelligence(intelligence_id="MES-001")
        assert m.domain == "mes"
        assert m.oee_pct == 0.0
        assert m.shutdown_risk_pct == 0.0

    def test_rca_defaults(self):
        r = RCAIntelligence(intelligence_id="RCA-001")
        assert r.domain == "rca"
        assert r.active_investigations == 0

    def test_ops_defaults(self):
        o = OperationalIntelligence(intelligence_id="OPS-001")
        assert o.domain == "operations"
        assert o.total_services == 0

    def test_governance_defaults(self):
        g = GovernanceIntelligence(intelligence_id="GOV-001")
        assert g.domain == "governance"
        assert g.compliance_pct == 100.0

    def test_reliability_defaults(self):
        r = ReliabilityIntelligence(intelligence_id="REL-001")
        assert r.domain == "reliability"
        assert r.overall_sla_pct == 100.0

    def test_financial_defaults(self):
        f = FinancialIntelligence(intelligence_id="FIN-001")
        assert f.domain == "financial"
        assert f.monthly_spend == 0.0

    def test_supply_chain_defaults(self):
        s = SupplyChainIntelligence(intelligence_id="SC-001")
        assert s.domain == "supply_chain"
        assert s.active_suppliers == 0

    def test_report_version(self):
        report = CrossDomainFabricReport(report_id="CF-TEST")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# MES Fabric
# ---------------------------------------------------------------------------

class TestMESIntelligenceFabric:
    def test_analyze(self):
        fabric = MESIntelligenceFabric()
        result = fabric.analyze({
            "oee_pct": 88.0, "quality_yield_pct": 97.0,
            "production_lines_active": 8,
            "bottleneck_stations": ["Station-3"],
            "cross_domain_signals": {"supply_chain": 0.7},
        })
        assert result["oee_pct"] == 88.0
        assert result["shutdown_risk_pct"] > 0

    def test_to_schema(self):
        fabric = MESIntelligenceFabric()
        result = fabric.analyze({"oee_pct": 85.0, "quality_yield_pct": 98.0})
        schema = fabric.to_schema(result)
        assert isinstance(schema, MESIntelligence)
        assert schema.oee_pct == 85.0


# ---------------------------------------------------------------------------
# RCA Fabric
# ---------------------------------------------------------------------------

class TestRCAIntelligenceFabric:
    def test_analyze(self):
        fabric = RCAIntelligenceFabric()
        result = fabric.analyze({
            "active_investigations": 3, "root_causes_identified": 2,
            "mean_time_to_detect_min": 25.0,
            "recurring_patterns": ["timeout-cascade"],
        })
        assert result["active_investigations"] == 3

    def test_to_schema(self):
        fabric = RCAIntelligenceFabric()
        result = fabric.analyze({"active_investigations": 1})
        schema = fabric.to_schema(result)
        assert isinstance(schema, RCAIntelligence)


# ---------------------------------------------------------------------------
# Ops Fabric
# ---------------------------------------------------------------------------

class TestOperationalIntelligenceFabric:
    def test_analyze(self):
        fabric = OperationalIntelligenceFabric()
        result = fabric.analyze({
            "total_services": 50, "healthy_services": 45,
            "degraded_services": 3, "incident_rate": 0.02,
            "change_success_rate": 95.0,
        })
        assert result["total_services"] == 50
        assert result["degraded_services"] == 3

    def test_to_schema(self):
        fabric = OperationalIntelligenceFabric()
        result = fabric.analyze({"total_services": 10, "healthy_services": 10})
        schema = fabric.to_schema(result)
        assert isinstance(schema, OperationalIntelligence)


# ---------------------------------------------------------------------------
# Governance Fabric
# ---------------------------------------------------------------------------

class TestGovernanceIntelligenceFabric:
    def test_analyze(self):
        fabric = GovernanceIntelligenceFabric()
        result = fabric.analyze({
            "policies_active": 25, "compliance_pct": 92.0,
            "audit_findings_open": 4, "pending_reviews": 7,
        })
        assert result["compliance_pct"] == 92.0

    def test_to_schema(self):
        fabric = GovernanceIntelligenceFabric()
        result = fabric.analyze({"policies_active": 10, "compliance_pct": 95.0})
        schema = fabric.to_schema(result)
        assert isinstance(schema, GovernanceIntelligence)


# ---------------------------------------------------------------------------
# Reliability Fabric
# ---------------------------------------------------------------------------

class TestReliabilityIntelligenceFabric:
    def test_analyze(self):
        fabric = ReliabilityIntelligenceFabric()
        result = fabric.analyze({
            "overall_sla_pct": 99.95, "error_budget_remaining_pct": 65.0,
            "slo_violations_this_month": 2,
            "top_failing_components": ["api-gateway"],
        })
        assert result["overall_sla_pct"] == 99.95

    def test_to_schema(self):
        fabric = ReliabilityIntelligenceFabric()
        result = fabric.analyze({"overall_sla_pct": 99.9})
        schema = fabric.to_schema(result)
        assert isinstance(schema, ReliabilityIntelligence)


# ---------------------------------------------------------------------------
# Financial Fabric
# ---------------------------------------------------------------------------

class TestFinancialIntelligenceFabric:
    def test_analyze(self):
        fabric = FinancialIntelligenceFabric()
        result = fabric.analyze({
            "monthly_spend": 7500.0, "monthly_budget": 10000.0,
            "cost_per_transaction": 0.05, "waste_pct": 12.0,
        })
        assert result["budget_utilization_pct"] == 75.0

    def test_to_schema(self):
        fabric = FinancialIntelligenceFabric()
        result = fabric.analyze({"monthly_spend": 5000.0, "monthly_budget": 10000.0})
        schema = fabric.to_schema(result)
        assert isinstance(schema, FinancialIntelligence)


# ---------------------------------------------------------------------------
# Supply Chain Fabric
# ---------------------------------------------------------------------------

class TestSupplyChainIntelligenceFabric:
    def test_analyze(self):
        fabric = SupplyChainIntelligenceFabric()
        result = fabric.analyze({
            "active_suppliers": 15, "on_time_delivery_pct": 85.0,
            "vendor_risk_score": 40.0, "inventory_health_pct": 90.0,
        })
        assert result["disruption_probability_pct"] > 0

    def test_to_schema(self):
        fabric = SupplyChainIntelligenceFabric()
        result = fabric.analyze({"active_suppliers": 5, "on_time_delivery_pct": 95.0})
        schema = fabric.to_schema(result)
        assert isinstance(schema, SupplyChainIntelligence)


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestCrossDomainFabricEngine:
    def test_singleton(self):
        e1 = CrossDomainFabricEngine.get_instance()
        e2 = CrossDomainFabricEngine.get_instance()
        assert e1 is e2
        CrossDomainFabricEngine.reset_instance()

    def test_assess_all_domains(self):
        engine = CrossDomainFabricEngine()
        report = engine.assess(data={
            "mes_data": {"oee_pct": 88.0, "quality_yield_pct": 97.0, "production_lines_active": 8},
            "rca_data": {"active_investigations": 3, "mean_time_to_detect_min": 25.0},
            "ops_data": {"total_services": 50, "healthy_services": 45, "degraded_services": 3},
            "governance_data": {"policies_active": 25, "compliance_pct": 92.0},
            "reliability_data": {"overall_sla_pct": 99.95, "slo_violations_this_month": 2},
            "financial_data": {"monthly_spend": 7500.0, "monthly_budget": 10000.0, "waste_pct": 12.0},
            "supply_chain_data": {"active_suppliers": 15, "on_time_delivery_pct": 85.0},
        })
        assert isinstance(report, CrossDomainFabricReport)
        assert len(report.mes_intelligence) == 1
        assert len(report.rca_intelligence) == 1
        assert len(report.operational_intelligence) == 1
        assert len(report.governance_intelligence) == 1
        assert len(report.reliability_intelligence) == 1
        assert len(report.financial_intelligence) == 1
        assert len(report.supply_chain_intelligence) == 1
        assert report.overall_fabric_health > 0
        assert len(report.summary) > 0
        CrossDomainFabricEngine.reset_instance()

    def test_assess_empty(self):
        engine = CrossDomainFabricEngine()
        report = engine.assess({})
        assert isinstance(report, CrossDomainFabricReport)
        assert len(report.mes_intelligence) == 1
        CrossDomainFabricEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestCrossDomainFabricReporter:
    def _make_report(self) -> CrossDomainFabricReport:
        mes = MESIntelligence(intelligence_id="MES-001", oee_pct=88.0, shutdown_risk_pct=12.0)
        rca = RCAIntelligence(intelligence_id="RCA-001", active_investigations=3)
        ops = OperationalIntelligence(intelligence_id="OPS-001", total_services=50, healthy_services=45)
        gov = GovernanceIntelligence(intelligence_id="GOV-001", compliance_pct=92.0)
        rel = ReliabilityIntelligence(intelligence_id="REL-001", overall_sla_pct=99.95)
        fin = FinancialIntelligence(intelligence_id="FIN-001", monthly_spend=7500.0, budget_utilization_pct=75.0)
        sc = SupplyChainIntelligence(intelligence_id="SC-001", disruption_probability_pct=22.0)
        return CrossDomainFabricReport(
            report_id="CF-TEST-001",
            mes_intelligence=[mes], rca_intelligence=[rca],
            operational_intelligence=[ops], governance_intelligence=[gov],
            reliability_intelligence=[rel], financial_intelligence=[fin],
            supply_chain_intelligence=[sc],
            summary="Test fabric report.",
            overall_fabric_health=85.0,
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CrossDomainFabricReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "CF-TEST-001"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CrossDomainFabricReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Cross-Domain Fabric Report" in content
            assert "MES" in content

    def test_export_grafana_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CrossDomainFabricReporter(output_dir=tmpdir)
            path = reporter.export_grafana_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
