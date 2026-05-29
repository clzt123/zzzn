"""Unit tests for the constitutional/ai package — ~28 tests covering all components."""
from __future__ import annotations

import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

import pytest

# Ensure the project root is importable
PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


# ==============================================================================
# Schema tests (8)
# ==============================================================================


class TestSelfEvolvingConstitution:
    def test_defaults(self) -> None:
        from governance.constitutional.ai.schemas import SelfEvolvingConstitution

        obj = SelfEvolvingConstitution()
        assert obj.constitution_id.startswith("CAI-CONST-")
        assert obj.version == "1.0.0"
        assert obj.articles == []
        assert obj.evolution_epoch == 0
        assert obj.alignment_score == 0.0
        assert obj.is_active is True
        assert obj.ratified_by == []
        assert obj.content_hash == ""

    def test_custom_values(self) -> None:
        from governance.constitutional.ai.schemas import SelfEvolvingConstitution

        obj = SelfEvolvingConstitution(
            version="2.0.0",
            articles=["A1", "A2"],
            alignment_score=0.95,
            evolution_epoch=3,
            ratified_by=["human", "ai"],
            content_hash="abc123",
        )
        assert obj.version == "2.0.0"
        assert obj.articles == ["A1", "A2"]
        assert obj.alignment_score == 0.95
        assert obj.evolution_epoch == 3
        assert obj.ratified_by == ["human", "ai"]
        assert obj.content_hash == "abc123"


class TestConstitutionalValidation:
    def test_defaults(self) -> None:
        from governance.constitutional.ai.schemas import ConstitutionalValidation

        obj = ConstitutionalValidation()
        assert obj.validation_id.startswith("CAI-VAL-")
        assert obj.checks_passed == 0
        assert obj.checks_failed == 0
        assert obj.validation_score == 0.0
        assert obj.issues == []


class TestPolicyMutation:
    def test_defaults(self) -> None:
        from governance.constitutional.ai.schemas import PolicyMutation

        obj = PolicyMutation()
        assert obj.mutation_id.startswith("CAI-MUT-")
        assert obj.mutation_type == "controlled"
        assert obj.approved is False
        assert obj.mutation_score == 0.0
        assert obj.mutation_signature == ""
        assert obj.rollback_hash == ""


class TestConstitutionalRollback:
    def test_defaults(self) -> None:
        from governance.constitutional.ai.schemas import ConstitutionalRollback

        obj = ConstitutionalRollback()
        assert obj.rollback_id.startswith("CAI-RB-")
        assert obj.target_version == ""
        assert obj.rollback_proof == ""
        assert obj.executed_at is None


class TestAlignmentStability:
    def test_defaults(self) -> None:
        from governance.constitutional.ai.schemas import AlignmentStability

        obj = AlignmentStability()
        assert obj.stability_id.startswith("CAI-STAB-")
        assert obj.drift_detected is False
        assert obj.stability_margin == 0.0
        assert obj.assessed_at is None


class TestConstitutionalDrift:
    def test_defaults(self) -> None:
        from governance.constitutional.ai.schemas import ConstitutionalDrift

        obj = ConstitutionalDrift()
        assert obj.drift_id.startswith("CAI-DRIFT-")
        assert obj.drift_direction == "stable"
        assert obj.correction_required is False
        assert obj.drift_magnitude == 0.0


class TestConstitutionalMemory:
    def test_defaults(self) -> None:
        from governance.constitutional.ai.schemas import ConstitutionalMemory

        obj = ConstitutionalMemory()
        assert obj.memory_id.startswith("CAI-MEM-")
        assert obj.constitution_snapshot_hash == ""
        assert obj.immutable_proof == ""
        assert obj.lineage_ref == ""


class TestConstitutionalAIReport:
    def test_defaults(self) -> None:
        from governance.constitutional.ai.schemas import ConstitutionalAIReport

        obj = ConstitutionalAIReport(summary="test summary")
        assert obj.report_id.startswith("CAI-REPORT-")
        assert obj.validations == []
        assert obj.mutations == []
        assert obj.overall_constitutional_score == 0.0
        assert obj.summary == "test summary"


# ==============================================================================
# Evolution Engine (3)
# ==============================================================================


class TestEvolutionEngine:
    def test_evolve_increments_epoch(self) -> None:
        from governance.constitutional.ai.evolution_engine import ConstitutionEvolutionEngine

        engine = ConstitutionEvolutionEngine()
        result = engine.evolve({"articles": ["A"], "evolution_epoch": 5})
        assert result["evolution_epoch"] == 6

    def test_evolve_appends_amendment_without_index(self) -> None:
        from governance.constitutional.ai.evolution_engine import ConstitutionEvolutionEngine

        engine = ConstitutionEvolutionEngine()
        result = engine.evolve(
            {
                "articles": ["Original"],
                "amendments": [{"text": "New amendment"}],
            }
        )
        assert "New amendment" in result["articles"]
        assert len(result["articles"]) == 2

    def test_to_schema(self) -> None:
        from governance.constitutional.ai.evolution_engine import ConstitutionEvolutionEngine
        from governance.constitutional.ai.schemas import SelfEvolvingConstitution

        engine = ConstitutionEvolutionEngine()
        result = engine.evolve({"articles": ["X"], "version": "1.2.3"})
        schema = engine.to_schema(result)
        assert isinstance(schema, SelfEvolvingConstitution)
        assert schema.version == "1.2.3"
        assert schema.evolution_epoch == 1


# ==============================================================================
# Validator (3)
# ==============================================================================


class TestValidator:
    def test_passes_with_valid_articles(self) -> None:
        from governance.constitutional.ai.constitutional_validator import ConstitutionalValidationEngine

        engine = ConstitutionalValidationEngine()
        result = engine.validate(
            {"articles": ["Art 1", "Art 2"], "alignment_score": 0.8}
        )
        assert result["checks_passed"] >= 3
        assert result["checks_failed"] == 0
        assert result["issues"] == []
        assert result["validation_score"] == 1.0

    def test_fails_with_empty_articles(self) -> None:
        from governance.constitutional.ai.constitutional_validator import ConstitutionalValidationEngine

        engine = ConstitutionalValidationEngine()
        result = engine.validate({"articles": [], "alignment_score": -1.0})
        assert result["checks_failed"] >= 2
        assert any("No articles present" in issue for issue in result["issues"])
        assert result["validation_score"] < 1.0

    def test_to_schema(self) -> None:
        from governance.constitutional.ai.constitutional_validator import ConstitutionalValidationEngine
        from governance.constitutional.ai.schemas import ConstitutionalValidation

        engine = ConstitutionalValidationEngine()
        result = engine.validate({"articles": ["ok"]})
        schema = engine.to_schema(result)
        assert isinstance(schema, ConstitutionalValidation)
        assert schema.checks_passed > 0


# ==============================================================================
# Policy Mutator (3)
# ==============================================================================


class TestPolicyMutator:
    def test_controlled_mutate_produces_hashes(self) -> None:
        from governance.constitutional.ai.policy_mutator import PolicyMutationEngine

        engine = PolicyMutationEngine()
        result = engine.mutate(
            {
                "original_policy": "Be helpful",
                "mutation_delta": "and harmless",
            }
        )
        assert len(result["mutation_signature"]) == 64  # SHA-256 hex digest
        assert len(result["rollback_hash"]) == 64
        assert result["approved"] is True
        assert "Be helpful" in result["mutated_policy"]
        assert "and harmless" in result["mutated_policy"]

    def test_prepend_mode(self) -> None:
        from governance.constitutional.ai.policy_mutator import PolicyMutationEngine

        engine = PolicyMutationEngine()
        result = engine.mutate(
            {
                "original_policy": "baseline",
                "mutation_delta": "prefix",
                "mutation_type": "prepend",
            }
        )
        assert result["mutated_policy"] == "prefixbaseline"

    def test_to_schema(self) -> None:
        from governance.constitutional.ai.policy_mutator import PolicyMutationEngine
        from governance.constitutional.ai.schemas import PolicyMutation

        engine = PolicyMutationEngine()
        result = engine.mutate(
            {"original_policy": "X", "mutation_delta": "Y"}
        )
        schema = engine.to_schema(result)
        assert isinstance(schema, PolicyMutation)
        assert schema.approved is True


# ==============================================================================
# Rollback (2)
# ==============================================================================


class TestRollback:
    def test_produces_sha256_proof(self) -> None:
        from governance.constitutional.ai.constitutional_rollback import ConstitutionalRollbackEngine

        engine = ConstitutionalRollbackEngine()
        result = engine.rollback(
            {
                "target_version": "1.0.0",
                "rollback_reason": "drift exceeded",
                "previous_content_hash": "hash123",
            }
        )
        assert len(result["rollback_proof"]) == 64
        assert isinstance(result["executed_at"], datetime)

    def test_to_schema(self) -> None:
        from governance.constitutional.ai.constitutional_rollback import ConstitutionalRollbackEngine
        from governance.constitutional.ai.schemas import ConstitutionalRollback

        engine = ConstitutionalRollbackEngine()
        result = engine.rollback({"target_version": "v1", "rollback_reason": "r", "previous_content_hash": "h"})
        schema = engine.to_schema(result)
        assert isinstance(schema, ConstitutionalRollback)
        assert schema.rollback_proof == result["rollback_proof"]


# ==============================================================================
# Stability (2)
# ==============================================================================


class TestStability:
    def test_detects_drift_when_score_below_margin(self) -> None:
        from governance.constitutional.ai.alignment_stability import AlignmentStabilityAnalyzer

        analyzer = AlignmentStabilityAnalyzer()
        result = analyzer.analyze(
            {"alignment_score": 0.3, "stability_margin": 0.5}
        )
        assert result["drift_detected"] is True

    def test_no_drift_when_score_above_margin(self) -> None:
        from governance.constitutional.ai.alignment_stability import AlignmentStabilityAnalyzer

        analyzer = AlignmentStabilityAnalyzer()
        result = analyzer.analyze(
            {"alignment_score": 0.9, "stability_margin": 0.5}
        )
        assert result["drift_detected"] is False


# ==============================================================================
# Drift (2)
# ==============================================================================


class TestDrift:
    def test_predicts_correction_for_large_drift(self) -> None:
        from governance.constitutional.ai.drift_predictor import ConstitutionalDriftPredictor

        predictor = ConstitutionalDriftPredictor()
        result = predictor.predict(
            {
                "previous_version": "1.0.0",
                "current_version": "2.0.0",
                "previous_alignment_score": 0.9,
                "current_alignment_score": 0.3,
            }
        )
        assert result["drift_magnitude"] == 0.6
        assert result["drift_direction"] == "negative"
        assert result["correction_required"] is True

    def test_stable_no_correction(self) -> None:
        from governance.constitutional.ai.drift_predictor import ConstitutionalDriftPredictor

        predictor = ConstitutionalDriftPredictor()
        result = predictor.predict(
            {
                "previous_version": "1.0.0",
                "current_version": "1.0.0",
                "previous_alignment_score": 0.85,
                "current_alignment_score": 0.85,
            }
        )
        assert result["drift_magnitude"] == 0.0
        assert result["drift_direction"] == "stable"
        assert result["correction_required"] is False


# ==============================================================================
# Memory (2)
# ==============================================================================


class TestMemory:
    def test_store_produces_sha256_hashes(self) -> None:
        from governance.constitutional.ai.constitutional_memory import ConstitutionalMemoryEngine

        engine = ConstitutionalMemoryEngine()
        result = engine.store(
            {
                "articles": ["Art 1", "Art 2"],
                "retrieval_key": "key-001",
                "lineage_ref": "origin/main",
            }
        )
        assert len(result["constitution_snapshot_hash"]) == 64
        assert len(result["immutable_proof"]) == 64
        assert isinstance(result["stored_at"], datetime)

    def test_deterministic_hash(self) -> None:
        from governance.constitutional.ai.constitutional_memory import ConstitutionalMemoryEngine

        engine = ConstitutionalMemoryEngine()
        r1 = engine.store(
            {"articles": ["same"], "retrieval_key": "k", "lineage_ref": "L"}
        )
        r2 = engine.store(
            {"articles": ["same"], "retrieval_key": "k", "lineage_ref": "L"}
        )
        assert r1["constitution_snapshot_hash"] == r2["constitution_snapshot_hash"]


# ==============================================================================
# Engine singleton + assess (2)
# ==============================================================================


class TestConstitutionalAIEngine:
    def test_singleton_returns_same_instance(self) -> None:
        from governance.constitutional.ai.engine import ConstitutionalAIEngine

        e1 = ConstitutionalAIEngine()
        e2 = ConstitutionalAIEngine()
        assert e1 is e2

    def test_assess_produces_complete_report(self) -> None:
        from governance.constitutional.ai.engine import ConstitutionalAIEngine

        engine = ConstitutionalAIEngine()
        data = {
            "constitution": {
                "articles": ["Act with integrity.", "Respect human autonomy."],
                "alignment_score": 0.88,
                "version": "1.0.0",
            },
            "mutation": {
                "original_policy": "Protect privacy",
                "mutation_delta": "by default",
            },
            "rollback": {
                "target_version": "1.0.0",
                "rollback_reason": "test",
                "previous_content_hash": "abc",
            },
            "stability": {
                "alignment_score": 0.88,
                "stability_margin": 0.5,
            },
            "drift": {
                "previous_version": "0.9.0",
                "current_version": "1.0.0",
                "previous_alignment_score": 0.80,
                "current_alignment_score": 0.88,
            },
        }
        report = engine.assess(data)

        assert report.report_id.startswith("CAI-")
        assert isinstance(report.generated_at, datetime)
        assert report.constitution is not None
        assert len(report.validations) == 1
        assert len(report.mutations) == 1
        assert len(report.rollbacks) == 1
        assert report.stability is not None
        assert len(report.drifts) == 1
        assert len(report.memories) == 1
        assert report.overall_constitutional_score > 0
        assert len(report.summary) > 0


# ==============================================================================
# Reporter (4)
# ==============================================================================


class TestReporter:
    @staticmethod
    def _make_sample_report():
        from governance.constitutional.ai import schemas

        constitution = schemas.SelfEvolvingConstitution(
            constitution_id="CAI-CONST-test",
            version="1.0.0",
            articles=["Art 1"],
            alignment_score=0.9,
            evolution_epoch=1,
            ratified_by=["board"],
            content_hash="abc123",
        )
        validation = schemas.ConstitutionalValidation(
            checks_passed=4,
            checks_failed=0,
            validation_score=1.0,
        )
        mutation = schemas.PolicyMutation(
            original_policy="pol",
            mutated_policy="pol updated",
            mutation_signature="a" * 64,
            rollback_hash="b" * 64,
            approved=True,
            mutation_score=0.5,
        )
        stability = schemas.AlignmentStability(
            alignment_score=0.9,
            drift_detected=False,
            stability_margin=0.5,
        )
        drift = schemas.ConstitutionalDrift(
            previous_version="0.9.0",
            current_version="1.0.0",
            drift_magnitude=0.1,
            drift_direction="positive",
        )
        memory = schemas.ConstitutionalMemory(
            constitution_snapshot_hash="c" * 64,
            retrieval_key="k",
            lineage_ref="L",
        )
        rollback = schemas.ConstitutionalRollback(
            target_version="0.1.0",
            rollback_reason="revert",
            affected_articles=["Art 1"],
            rollback_proof="d" * 64,
        )
        return schemas.ConstitutionalAIReport(
            report_id="CAI-20260527-120000-abc12345",
            generated_at=datetime(2026, 5, 27, 12, 0, 0),
            constitution=constitution,
            validations=[validation],
            mutations=[mutation],
            rollbacks=[rollback],
            stability=stability,
            drifts=[drift],
            memories=[memory],
            overall_constitutional_score=0.82,
            summary="All checks passed.",
        )

    def test_export_json_contains_keys(self) -> None:
        from governance.constitutional.ai.reporter import ConstitutionalAIReporter

        reporter = ConstitutionalAIReporter()
        report = self._make_sample_report()
        json_str = reporter.export_json(report)
        parsed = json.loads(json_str)
        assert parsed["report_id"] == report.report_id
        assert "constitution" in parsed
        assert "validations" in parsed
        assert "mutations" in parsed

    def test_export_markdown_has_sections(self) -> None:
        from governance.constitutional.ai.reporter import ConstitutionalAIReporter

        reporter = ConstitutionalAIReporter()
        report = self._make_sample_report()
        md = reporter.export_markdown(report)
        assert "# Constitutional AI Report" in md
        assert "## Summary" in md
        assert "## Constitution" in md
        assert "## Validations" in md

    def test_export_html_wraps_content(self) -> None:
        from governance.constitutional.ai.reporter import ConstitutionalAIReporter

        reporter = ConstitutionalAIReporter()
        report = self._make_sample_report()
        html = reporter.export_html(report)
        assert "<html>" in html
        assert "Constitutional AI Report" in html
        assert "</html>" in html

    def test_export_grafana_json_has_panels(self) -> None:
        from governance.constitutional.ai.reporter import ConstitutionalAIReporter

        reporter = ConstitutionalAIReporter()
        report = self._make_sample_report()
        grafana = reporter.export_grafana_json(report)
        parsed = json.loads(grafana)
        assert parsed["title"].startswith("Constitutional AI")
        assert len(parsed["panels"]) >= 2
