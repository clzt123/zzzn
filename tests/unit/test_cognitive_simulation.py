"""tests/unit/test_cognitive_simulation.py — tests for cognitive simulation framework"""

from __future__ import annotations

import json
import os
import tempfile

import pytest

from simulation.cognitive.schemas import (
    EnterpriseReplay,
    PolicyReplay,
    RegionReplay,
    IncidentReplay,
    GovernanceReplay,
    StrategyReplay,
    CognitiveSimulationReport,
)
from simulation.cognitive.enterprise_replay import EnterpriseReplayer
from simulation.cognitive.policy_replay import PolicyReplayer
from simulation.cognitive.region_replay import RegionReplayer
from simulation.cognitive.incident_replay import IncidentReplayer
from simulation.cognitive.governance_replay import GovernanceReplayer
from simulation.cognitive.strategy_replay import StrategyReplayer
from simulation.cognitive.engine import CognitiveSimulationEngine
from simulation.cognitive.reporter import CognitiveSimulationReporter


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------

class TestSimulationSchemas:
    def test_enterprise_replay_defaults(self):
        e = EnterpriseReplay(replay_id="ER-001")
        assert e.deterministic is False
        assert e.outputs_match is True

    def test_policy_replay_defaults(self):
        p = PolicyReplay(replay_id="PR-001")
        assert p.reasoning_match is True

    def test_region_replay_defaults(self):
        r = RegionReplay(replay_id="RR-001")
        assert r.score_match is True

    def test_incident_replay_defaults(self):
        i = IncidentReplay(replay_id="IR-001")
        assert i.priority_match is True

    def test_governance_replay_defaults(self):
        g = GovernanceReplay(replay_id="GR-001")
        assert g.compliance_match is True

    def test_strategy_replay_defaults(self):
        s = StrategyReplay(replay_id="SR-001")
        assert s.recommendation_match is True

    def test_report_version(self):
        report = CognitiveSimulationReport(report_id="SC-TEST")
        assert report.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# EnterpriseReplayer
# ---------------------------------------------------------------------------

class TestEnterpriseReplayer:
    def test_replay(self):
        replayer = EnterpriseReplayer()
        result = replayer.replay({"report_id": "GE-001", "inputs": {"regions": 3}}, seed=123)
        assert result["deterministic"] is True
        assert result["outputs_match"] is True

    def test_to_schema(self):
        replayer = EnterpriseReplayer()
        result = replayer.replay({"report_id": "GE-001"})
        schema = replayer.to_schema(result)
        assert isinstance(schema, EnterpriseReplay)


# ---------------------------------------------------------------------------
# PolicyReplayer
# ---------------------------------------------------------------------------

class TestPolicyReplayer:
    def test_replay(self):
        replayer = PolicyReplayer()
        result = replayer.replay({"policy_id": "POL-001", "reasoning_output": "compliant"})
        assert result["reasoning_match"] is True

    def test_to_schema(self):
        replayer = PolicyReplayer()
        result = replayer.replay({"policy_id": "POL-001"})
        schema = replayer.to_schema(result)
        assert isinstance(schema, PolicyReplay)


# ---------------------------------------------------------------------------
# RegionReplayer
# ---------------------------------------------------------------------------

class TestRegionReplayer:
    def test_replay(self):
        replayer = RegionReplayer()
        result = replayer.replay({"region_id": "us-east", "health_score": 95.0})
        assert result["score_match"] is True

    def test_to_schema(self):
        replayer = RegionReplayer()
        result = replayer.replay({"region_id": "us-east", "health_score": 90.0})
        schema = replayer.to_schema(result)
        assert isinstance(schema, RegionReplay)


# ---------------------------------------------------------------------------
# IncidentReplayer
# ---------------------------------------------------------------------------

class TestIncidentReplayer:
    def test_replay(self):
        replayer = IncidentReplayer()
        result = replayer.replay({"incident_id": "INC-001", "priority_score": 85.0})
        assert result["priority_match"] is True

    def test_to_schema(self):
        replayer = IncidentReplayer()
        schema = replayer.to_schema(replayer.replay({"incident_id": "INC-001"}))
        assert isinstance(schema, IncidentReplay)


# ---------------------------------------------------------------------------
# GovernanceReplayer
# ---------------------------------------------------------------------------

class TestGovernanceReplayer:
    def test_replay(self):
        replayer = GovernanceReplayer()
        result = replayer.replay({"policy_id": "POL-A", "compliance_result": "compliant"})
        assert result["compliance_match"] is True

    def test_to_schema(self):
        replayer = GovernanceReplayer()
        schema = replayer.to_schema(replayer.replay({"policy_id": "POL-A"}))
        assert isinstance(schema, GovernanceReplay)


# ---------------------------------------------------------------------------
# StrategyReplayer
# ---------------------------------------------------------------------------

class TestStrategyReplayer:
    def test_replay(self):
        replayer = StrategyReplayer()
        result = replayer.replay({"strategy_id": "STR-001", "recommendation": "Scale up"})
        assert result["recommendation_match"] is True

    def test_to_schema(self):
        replayer = StrategyReplayer()
        schema = replayer.to_schema(replayer.replay({"strategy_id": "STR-001"}))
        assert isinstance(schema, StrategyReplay)


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------

class TestCognitiveSimulationEngine:
    def test_singleton(self):
        e1 = CognitiveSimulationEngine.get_instance()
        e2 = CognitiveSimulationEngine.get_instance()
        assert e1 is e2
        CognitiveSimulationEngine.reset_instance()

    def test_assess(self):
        engine = CognitiveSimulationEngine()
        report = engine.assess(data={
            "seed": 99,
            "enterprise_replay_data": {"report_id": "GE-001"},
            "policy_replay_data": {"policy_id": "POL-001"},
            "region_replay_data": {"region_id": "us-east", "health_score": 95.0},
            "incident_replay_data": {"incident_id": "INC-001", "priority_score": 80.0},
            "governance_replay_data": {"policy_id": "POL-A", "compliance_result": "compliant"},
            "strategy_replay_data": {"strategy_id": "STR-001", "recommendation": "Scale up"},
        })
        assert isinstance(report, CognitiveSimulationReport)
        assert len(report.enterprise_replays) == 1
        assert len(report.policy_replays) == 1
        assert len(report.region_replays) == 1
        assert len(report.incident_replays) == 1
        assert len(report.governance_replays) == 1
        assert len(report.strategy_replays) == 1
        assert report.overall_determinism_pct == 100.0
        CognitiveSimulationEngine.reset_instance()

    def test_assess_empty(self):
        engine = CognitiveSimulationEngine()
        report = engine.assess({})
        assert isinstance(report, CognitiveSimulationReport)
        assert report.summary == "No data available"
        CognitiveSimulationEngine.reset_instance()


# ---------------------------------------------------------------------------
# Reporter
# ---------------------------------------------------------------------------

class TestCognitiveSimulationReporter:
    def _make_report(self) -> CognitiveSimulationReport:
        enterprise = [EnterpriseReplay(replay_id="ER-001", original_report_id="GE-001", deterministic=True)]
        return CognitiveSimulationReport(
            report_id="SC-TEST-001",
            enterprise_replays=enterprise,
            summary="Test simulation report.",
            overall_determinism_pct=100.0,
        )

    def test_export_json(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CognitiveSimulationReporter(output_dir=tmpdir)
            path = reporter.export_json(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            assert data["report_id"] == "SC-TEST-001"

    def test_export_markdown(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CognitiveSimulationReporter(output_dir=tmpdir)
            path = reporter.export_markdown(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "Cognitive Simulation Report" in content

    def test_export_html(self):
        report = self._make_report()
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = CognitiveSimulationReporter(output_dir=tmpdir)
            path = reporter.export_html(report)
            assert os.path.exists(path)
            with open(path, encoding="utf-8") as f:
                content = f.read()
            assert "<!DOCTYPE html>" in content
