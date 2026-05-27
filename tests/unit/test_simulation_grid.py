"""tests/unit/test_simulation_grid.py — tests for simulation grid framework"""

from __future__ import annotations

import json
import os
import tempfile
import uuid

import pytest

from simulation.grid.schemas import (
    EnterpriseScaleReplay,
    InfrastructureReplay,
    GovernanceReplay,
    SovereigntyReplay,
    RegionalReplay,
    CrossDomainReplay,
    NeuralGraphReplay,
    SimulationGridReport,
)
from simulation.grid.enterprise_replay import EnterpriseScaleReplayer
from simulation.grid.infrastructure_replay import InfrastructureReplayer
from simulation.grid.governance_replay import GovernanceReplayer
from simulation.grid.sovereignty_replay import SovereigntyReplayer
from simulation.grid.regional_replay import RegionalReplayer
from simulation.grid.cross_domain_replay import CrossDomainReplayer
from simulation.grid.neural_graph_replay import NeuralGraphReplayer
from simulation.grid.engine import SimulationGridEngine
from simulation.grid.reporter import SimulationGridReporter


# ---------------------------------------------------------------------------
# Schemas (8 tests)
# ---------------------------------------------------------------------------

class TestSimulationGridSchemas:
    def test_enterprise_scale_replay_defaults(self):
        e = EnterpriseScaleReplay()
        assert e.__version__ == "1.0.0"
        assert isinstance(e.id, uuid.UUID)
        assert e.replay_hash == ""
        assert e.seed == 0
        assert e.immutable_manifest == ""
        assert e.deterministic is False
        assert e.outputs_match is True
        assert e.scale_factor == 1.0
        assert e.deployment_count == 0

    def test_infrastructure_replay_defaults(self):
        i = InfrastructureReplay()
        assert i.__version__ == "1.0.0"
        assert isinstance(i.id, uuid.UUID)
        assert i.replay_hash == ""
        assert i.seed == 0
        assert i.immutable_manifest == ""
        assert i.resource_type == ""
        assert i.rollback_safe is True

    def test_governance_replay_defaults(self):
        g = GovernanceReplay()
        assert g.__version__ == "1.0.0"
        assert isinstance(g.id, uuid.UUID)
        assert g.replay_hash == ""
        assert g.seed == 0
        assert g.immutable_manifest == ""
        assert g.compliance_status == "compliant"
        assert g.audit_match is True
        assert g.approval_chain == []

    def test_sovereignty_replay_defaults(self):
        s = SovereigntyReplay()
        assert s.__version__ == "1.0.0"
        assert isinstance(s.id, uuid.UUID)
        assert s.replay_hash == ""
        assert s.seed == 0
        assert s.immutable_manifest == ""
        assert s.data_sovereignty_check == "passed"
        assert s.boundary_respected is True
        assert s.compliance_match is True

    def test_regional_replay_defaults(self):
        r = RegionalReplay()
        assert r.__version__ == "1.0.0"
        assert isinstance(r.id, uuid.UUID)
        assert r.replay_hash == ""
        assert r.seed == 0
        assert r.immutable_manifest == ""
        assert r.availability_pct == 100.0
        assert r.health_score == 100.0
        assert r.score_match is True

    def test_cross_domain_replay_defaults(self):
        c = CrossDomainReplay()
        assert c.__version__ == "1.0.0"
        assert isinstance(c.id, uuid.UUID)
        assert c.replay_hash == ""
        assert c.seed == 0
        assert c.immutable_manifest == ""
        assert c.source_domain == ""
        assert c.target_domain == ""
        assert c.domain_match is True

    def test_neural_graph_replay_defaults(self):
        n = NeuralGraphReplay()
        assert n.__version__ == "1.0.0"
        assert isinstance(n.id, uuid.UUID)
        assert n.replay_hash == ""
        assert n.seed == 0
        assert n.immutable_manifest == ""
        assert n.node_count == 0
        assert n.edge_count == 0
        assert n.graph_match is True

    def test_report_version_and_id(self):
        report = SimulationGridReport(report_id="SIMG-TEST")
        assert report.__version__ == "1.0.0"
        assert report.report_id == "SIMG-TEST"
        assert report.overall_score == 100.0
        assert report.total_replays == 0


# ---------------------------------------------------------------------------
# EnterpriseScaleReplayer (2 tests)
# ---------------------------------------------------------------------------

class TestEnterpriseScaleReplayer:
    def test_replay_generates_hash(self):
        replayer = EnterpriseScaleReplayer()
        result = replayer.replay({"scale_factor": 2.0, "deployment_count": 10, "global_regions": 5, "manifest": "m1"}, seed=123)
        assert result["replay_hash"] != ""
        assert len(result["replay_hash"]) == 64
        assert result["seed"] == 123
        assert result["deterministic"] is True
        assert result["outputs_match"] is True
        assert result["scale_factor"] == 2.0

    def test_to_schema(self):
        replayer = EnterpriseScaleReplayer()
        result = replayer.replay({"scale_factor": 3.0, "manifest": "enterprise-v1"})
        schema = replayer.to_schema(result)
        assert isinstance(schema, EnterpriseScaleReplay)
        assert schema.scale_factor == 3.0
        assert schema.immutable_manifest == "enterprise-v1"
        assert schema.replay_hash != ""


# ---------------------------------------------------------------------------
# InfrastructureReplayer (2 tests)
# ---------------------------------------------------------------------------

class TestInfrastructureReplayer:
    def test_replay_generates_hash(self):
        replayer = InfrastructureReplayer()
        result = replayer.replay({"resource_type": "database", "change_type": "scale-up", "recovery_time_ms": 500.0, "dependency_count": 3, "manifest": "infra-v1"}, seed=99)
        assert result["replay_hash"] != ""
        assert len(result["replay_hash"]) == 64
        assert result["change_hash"] != ""
        assert result["resource_type"] == "database"
        assert result["rollback_safe"] is True

    def test_to_schema(self):
        replayer = InfrastructureReplayer()
        result = replayer.replay({"resource_type": "cache", "change_type": "restart"})
        schema = replayer.to_schema(result)
        assert isinstance(schema, InfrastructureReplay)
        assert schema.resource_type == "cache"
        assert schema.change_type == "restart"


# ---------------------------------------------------------------------------
# GovernanceReplayer (2 tests)
# ---------------------------------------------------------------------------

class TestGovernanceReplayer:
    def test_replay_with_lineage(self):
        replayer = GovernanceReplayer()
        result = replayer.replay({"policy_id": "POL-GRID-01", "decision_type": "approve", "compliance_status": "compliant", "approval_chain": ["auditor-1", "auditor-2"], "manifest": "gov-v1"}, seed=42)
        assert result["replay_hash"] != ""
        assert result["lineage_hash"] != ""
        assert result["audit_match"] is True
        assert len(result["approval_chain"]) == 2

    def test_to_schema(self):
        replayer = GovernanceReplayer()
        result = replayer.replay({"policy_id": "POL-GRID-02"})
        schema = replayer.to_schema(result)
        assert isinstance(schema, GovernanceReplay)
        assert schema.policy_id == "POL-GRID-02"
        assert schema.compliance_status == "compliant"


# ---------------------------------------------------------------------------
# SovereigntyReplayer (2 tests)
# ---------------------------------------------------------------------------

class TestSovereigntyReplayer:
    def test_replay_generates_hash(self):
        replayer = SovereigntyReplayer()
        result = replayer.replay({"region_code": "eu-west", "data_sovereignty_check": "passed", "jurisdiction": "GDPR", "audit_trail": "audit-001", "manifest": "sov-v1"}, seed=77)
        assert result["replay_hash"] != ""
        assert len(result["replay_hash"]) == 64
        assert result["data_sovereignty_check"] == "passed"
        assert result["boundary_respected"] is True
        assert result["compliance_match"] is True

    def test_to_schema(self):
        replayer = SovereigntyReplayer()
        result = replayer.replay({"region_code": "us-east", "jurisdiction": "CCPA"})
        schema = replayer.to_schema(result)
        assert isinstance(schema, SovereigntyReplay)
        assert schema.region_code == "us-east"
        assert schema.jurisdiction == "CCPA"


# ---------------------------------------------------------------------------
# RegionalReplayer (2 tests)
# ---------------------------------------------------------------------------

class TestRegionalReplayer:
    def test_replay_generates_hash(self):
        replayer = RegionalReplayer()
        result = replayer.replay({"region_id": "ap-southeast", "latency_ms": 25.0, "throughput_mbps": 1000.0, "availability_pct": 99.99, "health_score": 98.0, "manifest": "reg-v1"}, seed=55)
        assert result["replay_hash"] != ""
        assert result["latency_ms"] == 25.0
        assert result["throughput_mbps"] == 1000.0
        assert result["score_match"] is True

    def test_to_schema(self):
        replayer = RegionalReplayer()
        result = replayer.replay({"region_id": "eu-central", "availability_pct": 99.5})
        schema = replayer.to_schema(result)
        assert isinstance(schema, RegionalReplay)
        assert schema.region_id == "eu-central"
        assert schema.availability_pct == 99.5


# ---------------------------------------------------------------------------
# CrossDomainReplayer (2 tests)
# ---------------------------------------------------------------------------

class TestCrossDomainReplayer:
    def test_replay_cross_domain(self):
        replayer = CrossDomainReplayer()
        result = replayer.replay({"source_domain": "finance", "target_domain": "logistics", "integration_points": 5, "coupling_score": 75.0, "manifest": "cd-v1"}, seed=33)
        assert result["replay_hash"] != ""
        assert result["bridge_hash"] != ""
        assert result["domain_match"] is True
        assert result["source_domain"] == "finance"
        assert result["target_domain"] == "logistics"

    def test_to_schema(self):
        replayer = CrossDomainReplayer()
        result = replayer.replay({"source_domain": "hr", "target_domain": "payroll"})
        schema = replayer.to_schema(result)
        assert isinstance(schema, CrossDomainReplay)
        assert schema.source_domain == "hr"
        assert schema.target_domain == "payroll"


# ---------------------------------------------------------------------------
# NeuralGraphReplayer (2 tests)
# ---------------------------------------------------------------------------

class TestNeuralGraphReplayer:
    def test_replay_neural_graph(self):
        replayer = NeuralGraphReplayer()
        result = replayer.replay({"graph_id": "neural-net-01", "node_count": 128, "edge_count": 512, "evolution_step": 10, "manifest": "ng-v1"}, seed=11)
        assert result["replay_hash"] != ""
        assert result["topology_hash"] != ""
        assert result["graph_match"] is True
        assert result["node_count"] == 128
        assert result["edge_count"] == 512

    def test_to_schema(self):
        replayer = NeuralGraphReplayer()
        result = replayer.replay({"graph_id": "neural-net-02", "evolution_step": 3})
        schema = replayer.to_schema(result)
        assert isinstance(schema, NeuralGraphReplay)
        assert schema.graph_id == "neural-net-02"
        assert schema.evolution_step == 3


# ---------------------------------------------------------------------------
# Engine (3 tests)
# ---------------------------------------------------------------------------

class TestSimulationGridEngine:
    def test_singleton(self):
        e1 = SimulationGridEngine.get_instance()
        e2 = SimulationGridEngine.get_instance()
        assert e1 is e2
        SimulationGridEngine.reset_instance()

    def test_assess_all_seven_domains(self):
        engine = SimulationGridEngine()
        report = engine.assess(data={
            "seed": 99,
            "enterprise_data": {"scale_factor": 2.0, "manifest": "m1"},
            "infrastructure_data": {"resource_type": "db", "change_type": "scale", "manifest": "m2"},
            "governance_data": {"policy_id": "POL-001", "manifest": "m3"},
            "sovereignty_data": {"region_code": "eu-west", "manifest": "m4"},
            "regional_data": {"region_id": "us-east", "manifest": "m5"},
            "cross_domain_data": {"source_domain": "a", "target_domain": "b", "manifest": "m6"},
            "neural_graph_data": {"graph_id": "ng-1", "manifest": "m7"},
        })
        assert isinstance(report, SimulationGridReport)
        assert report.total_replays == 7
        assert len(report.enterprise_data) == 1
        assert len(report.infrastructure_data) == 1
        assert len(report.governance_data) == 1
        assert len(report.sovereignty_data) == 1
        assert len(report.regional_data) == 1
        assert len(report.cross_domain_data) == 1
        assert len(report.neural_graph_data) == 1
        assert report.overall_score == 100.0
        assert report.report_id.startswith("SIMG-")
        SimulationGridEngine.reset_instance()

    def test_assess_empty(self):
        engine = SimulationGridEngine()
        report = engine.assess({})
        assert isinstance(report, SimulationGridReport)
        assert report.total_replays == 0
        assert report.summary == "No simulation grid data available"
        SimulationGridEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter (4 tests)
# ---------------------------------------------------------------------------

class TestSimulationGridReporter:
    def _make_report(self) -> SimulationGridReport:
        enterprise = [EnterpriseScaleReplay(
            replay_hash="abc123",
            seed=42,
            immutable_manifest="m1",
            scale_factor=2.0,
            deployment_count=10,
            global_regions=5,
            consistency_score=98.0,
            deterministic=True,
            outputs_match=True,
        )]
        infrastructure = [InfrastructureReplay(
            replay_hash="def456",
            seed=42,
            immutable_manifest="m2",
            resource_type="database",
            change_type="scale-up",
            recovery_time_ms=500.0,
            dependency_count=3,
            change_hash="def456",
            rollback_safe=True,
        )]
        return SimulationGridReport(
            report_id="SIMG-TEST-001",
            enterprise_data=enterprise,
            infrastructure_data=infrastructure,
            governance_data=[],
            sovereignty_data=[],
            regional_data=[],
            cross_domain_data=[],
            neural_graph_data=[],
            summary="Test simulation grid report.",
            overall_score=98.0,
            total_replays=2,
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SimulationGridReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "SIMG-TEST-001"
            assert data["overall_score"] == 98.0

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SimulationGridReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Simulation Grid Report" in content
            assert "SIMG-TEST-001" in content
            assert "Enterprise Data" in content
            assert "Infrastructure Data" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SimulationGridReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
            assert "Simulation Grid Report" in content

    def test_export_grafana_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = SimulationGridReporter(output_dir=tmpdir)
            path = reporter.export_grafana_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert "dashboard" in data
            assert data["dashboard"]["title"].startswith("Simulation Grid")
            assert len(data["dashboard"]["panels"]) >= 2
