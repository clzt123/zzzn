from __future__ import annotations

import hashlib
import json
import os
import tempfile
import threading
import uuid

import pytest

from governance.operations_council.schemas import (
    PREFIX,
    AIChangeReview,
    ConstitutionalOverride,
    CouncilDecision,
    ExecutiveReviewSchedule,
    GovernanceDriftReview,
    IncidentAdjudication,
    MonthlyOperationalReview,
    OperationsCouncilReport,
)
from governance.operations_council.change_review import AIChangeReviewBoard
from governance.operations_council.monthly_review import MonthlyOperationalReviewer
from governance.operations_council.drift_review import GovernanceDriftReviewer
from governance.operations_council.incident_adjudication import IncidentAdjudicationEngine
from governance.operations_council.constitutional_override import ConstitutionalOverrideTracker
from governance.operations_council.council_decision import CouncilDecisionRecorder
from governance.operations_council.review_scheduler import ExecutiveReviewScheduler
from governance.operations_council.engine import OperationsCouncilEngine
from governance.operations_council.reporter import OperationsCouncilReporter


# ---------------------------------------------------------------------------
# Schema default tests
# ---------------------------------------------------------------------------

class TestAIChangeReviewDefaults:
    def test_review_id_prefix(self) -> None:
        obj = AIChangeReview()
        assert obj.review_id.startswith("GOC-CR-")

    def test_changes_reviewed_default(self) -> None:
        obj = AIChangeReview()
        assert obj.changes_reviewed == 0

    def test_changes_approved_default(self) -> None:
        obj = AIChangeReview()
        assert obj.changes_approved == 0

    def test_changes_rejected_default(self) -> None:
        obj = AIChangeReview()
        assert obj.changes_rejected == 0

    def test_review_decisions_default(self) -> None:
        obj = AIChangeReview()
        assert obj.review_decisions == []

    def test_review_hash_default(self) -> None:
        obj = AIChangeReview()
        assert obj.review_hash == ""

    def test_review_completeness_default(self) -> None:
        obj = AIChangeReview()
        assert obj.review_completeness == 0.0


class TestAIChangeReviewCustom:
    def test_custom_values(self) -> None:
        obj = AIChangeReview(
            review_id="GOC-CR-abcdef01",
            changes_reviewed=10,
            changes_approved=7,
            changes_rejected=3,
            review_decisions=["approved", "rejected"],
            review_hash="abc123",
            review_completeness=1.0,
        )
        assert obj.changes_reviewed == 10
        assert obj.changes_approved == 7
        assert obj.changes_rejected == 3
        assert obj.review_decisions == ["approved", "rejected"]
        assert obj.review_hash == "abc123"
        assert obj.review_completeness == 1.0

    def test_version_attribute(self) -> None:
        obj = AIChangeReview()
        assert obj.__version__ == "1.0.0"


class TestMonthlyOperationalReviewDefaults:
    def test_review_id_prefix(self) -> None:
        obj = MonthlyOperationalReview()
        assert obj.review_id.startswith("GOC-MO-")

    def test_month_label_default(self) -> None:
        obj = MonthlyOperationalReview()
        assert obj.month_label == ""

    def test_kpis_reviewed_default(self) -> None:
        obj = MonthlyOperationalReview()
        assert obj.kpis_reviewed == 0

    def test_kpi_pass_rate_default(self) -> None:
        obj = MonthlyOperationalReview()
        assert obj.kpi_pass_rate == 0.0

    def test_review_findings_default(self) -> None:
        obj = MonthlyOperationalReview()
        assert obj.review_findings == []

    def test_monthly_hash_default(self) -> None:
        obj = MonthlyOperationalReview()
        assert obj.monthly_hash == ""


class TestMonthlyOperationalReviewCustom:
    def test_custom_values(self) -> None:
        obj = MonthlyOperationalReview(
            review_id="GOC-MO-abcdef01",
            month_label="2026-05",
            kpis_reviewed=20,
            kpi_pass_rate=0.85,
            review_findings=["finding1"],
            monthly_hash="def456",
        )
        assert obj.month_label == "2026-05"
        assert obj.kpis_reviewed == 20
        assert obj.kpi_pass_rate == 0.85
        assert obj.review_findings == ["finding1"]
        assert obj.monthly_hash == "def456"

    def test_version_attribute(self) -> None:
        obj = MonthlyOperationalReview()
        assert obj.__version__ == "1.0.0"


class TestGovernanceDriftReviewDefaults:
    def test_drift_id_prefix(self) -> None:
        obj = GovernanceDriftReview()
        assert obj.drift_id.startswith("GOC-GD-")

    def test_drift_detected_default(self) -> None:
        obj = GovernanceDriftReview()
        assert obj.drift_detected is False

    def test_drift_magnitude_default(self) -> None:
        obj = GovernanceDriftReview()
        assert obj.drift_magnitude == 0.0

    def test_policy_deviations_default(self) -> None:
        obj = GovernanceDriftReview()
        assert obj.policy_deviations == 0

    def test_drift_evidence_default(self) -> None:
        obj = GovernanceDriftReview()
        assert obj.drift_evidence == []

    def test_drift_hash_default(self) -> None:
        obj = GovernanceDriftReview()
        assert obj.drift_hash == ""


class TestGovernanceDriftReviewCustom:
    def test_custom_values(self) -> None:
        obj = GovernanceDriftReview(
            drift_id="GOC-GD-abcdef01",
            drift_detected=True,
            drift_magnitude=0.5,
            policy_deviations=3,
            drift_evidence=["policy A violated"],
            drift_hash="ghi789",
        )
        assert obj.drift_detected is True
        assert obj.drift_magnitude == 0.5
        assert obj.policy_deviations == 3
        assert obj.drift_evidence == ["policy A violated"]
        assert obj.drift_hash == "ghi789"

    def test_version_attribute(self) -> None:
        obj = GovernanceDriftReview()
        assert obj.__version__ == "1.0.0"


class TestIncidentAdjudicationDefaults:
    def test_adjudication_id_prefix(self) -> None:
        obj = IncidentAdjudication()
        assert obj.adjudication_id.startswith("GOC-IA-")

    def test_incidents_adjudicated_default(self) -> None:
        obj = IncidentAdjudication()
        assert obj.incidents_adjudicated == 0

    def test_adjudication_accuracy_default(self) -> None:
        obj = IncidentAdjudication()
        assert obj.adjudication_accuracy == 0.0

    def test_adjudication_rulings_default(self) -> None:
        obj = IncidentAdjudication()
        assert obj.adjudication_rulings == []

    def test_ruling_hash_default(self) -> None:
        obj = IncidentAdjudication()
        assert obj.ruling_hash == ""

    def test_appeals_filed_default(self) -> None:
        obj = IncidentAdjudication()
        assert obj.appeals_filed == 0


class TestIncidentAdjudicationCustom:
    def test_custom_values(self) -> None:
        obj = IncidentAdjudication(
            adjudication_id="GOC-IA-abcdef01",
            incidents_adjudicated=5,
            adjudication_accuracy=0.9,
            adjudication_rulings=["ruling1"],
            ruling_hash="jkl012",
            appeals_filed=2,
        )
        assert obj.incidents_adjudicated == 5
        assert obj.adjudication_accuracy == 0.9
        assert obj.adjudication_rulings == ["ruling1"]
        assert obj.ruling_hash == "jkl012"
        assert obj.appeals_filed == 2

    def test_version_attribute(self) -> None:
        obj = IncidentAdjudication()
        assert obj.__version__ == "1.0.0"


class TestConstitutionalOverrideDefaults:
    def test_override_id_prefix(self) -> None:
        obj = ConstitutionalOverride()
        assert obj.override_id.startswith("GOC-CO-")

    def test_overrides_requested_default(self) -> None:
        obj = ConstitutionalOverride()
        assert obj.overrides_requested == 0

    def test_overrides_granted_default(self) -> None:
        obj = ConstitutionalOverride()
        assert obj.overrides_granted == 0

    def test_override_rationale_default(self) -> None:
        obj = ConstitutionalOverride()
        assert obj.override_rationale == []

    def test_override_hash_default(self) -> None:
        obj = ConstitutionalOverride()
        assert obj.override_hash == ""

    def test_executive_signoff_default(self) -> None:
        obj = ConstitutionalOverride()
        assert obj.executive_signoff is False


class TestConstitutionalOverrideCustom:
    def test_custom_values(self) -> None:
        obj = ConstitutionalOverride(
            override_id="GOC-CO-abcdef01",
            overrides_requested=3,
            overrides_granted=1,
            override_rationale=["urgent fix"],
            override_hash="mno345",
            executive_signoff=True,
        )
        assert obj.overrides_requested == 3
        assert obj.overrides_granted == 1
        assert obj.override_rationale == ["urgent fix"]
        assert obj.override_hash == "mno345"
        assert obj.executive_signoff is True

    def test_version_attribute(self) -> None:
        obj = ConstitutionalOverride()
        assert obj.__version__ == "1.0.0"


class TestCouncilDecisionDefaults:
    def test_decision_id_prefix(self) -> None:
        obj = CouncilDecision()
        assert obj.decision_id.startswith("GOC-CD-")

    def test_decisions_made_default(self) -> None:
        obj = CouncilDecision()
        assert obj.decisions_made == 0

    def test_unanimous_decisions_default(self) -> None:
        obj = CouncilDecision()
        assert obj.unanimous_decisions == 0

    def test_dissenting_opinions_default(self) -> None:
        obj = CouncilDecision()
        assert obj.dissenting_opinions == 0

    def test_decision_hash_default(self) -> None:
        obj = CouncilDecision()
        assert obj.decision_hash == ""

    def test_immutable_record_default(self) -> None:
        obj = CouncilDecision()
        assert obj.immutable_record is True


class TestCouncilDecisionCustom:
    def test_custom_values(self) -> None:
        obj = CouncilDecision(
            decision_id="GOC-CD-abcdef01",
            decisions_made=4,
            unanimous_decisions=3,
            dissenting_opinions=1,
            decision_hash="pqr678",
            immutable_record=False,
        )
        assert obj.decisions_made == 4
        assert obj.unanimous_decisions == 3
        assert obj.dissenting_opinions == 1
        assert obj.decision_hash == "pqr678"
        assert obj.immutable_record is False

    def test_version_attribute(self) -> None:
        obj = CouncilDecision()
        assert obj.__version__ == "1.0.0"


class TestExecutiveReviewScheduleDefaults:
    def test_schedule_id_prefix(self) -> None:
        obj = ExecutiveReviewSchedule()
        assert obj.schedule_id.startswith("GOC-ER-")

    def test_scheduled_reviews_default(self) -> None:
        obj = ExecutiveReviewSchedule()
        assert obj.scheduled_reviews == 0

    def test_reviews_completed_default(self) -> None:
        obj = ExecutiveReviewSchedule()
        assert obj.reviews_completed == 0

    def test_upcoming_deadlines_default(self) -> None:
        obj = ExecutiveReviewSchedule()
        assert obj.upcoming_deadlines == []

    def test_schedule_hash_default(self) -> None:
        obj = ExecutiveReviewSchedule()
        assert obj.schedule_hash == ""

    def test_compliance_score_default(self) -> None:
        obj = ExecutiveReviewSchedule()
        assert obj.compliance_score == 0.0


class TestExecutiveReviewScheduleCustom:
    def test_custom_values(self) -> None:
        obj = ExecutiveReviewSchedule(
            schedule_id="GOC-ER-abcdef01",
            scheduled_reviews=10,
            reviews_completed=8,
            upcoming_deadlines=["2026-06-01"],
            schedule_hash="stu901",
            compliance_score=0.8,
        )
        assert obj.scheduled_reviews == 10
        assert obj.reviews_completed == 8
        assert obj.upcoming_deadlines == ["2026-06-01"]
        assert obj.schedule_hash == "stu901"
        assert obj.compliance_score == 0.8

    def test_version_attribute(self) -> None:
        obj = ExecutiveReviewSchedule()
        assert obj.__version__ == "1.0.0"


class TestOperationsCouncilReportDefaults:
    def test_report_id_prefix(self) -> None:
        obj = OperationsCouncilReport()
        assert obj.report_id.startswith("GOC-")
        assert len(obj.report_id.split("-")) == 4

    def test_generated_at_not_none(self) -> None:
        obj = OperationsCouncilReport()
        assert obj.generated_at is not None

    def test_all_sub_reports_none_by_default(self) -> None:
        obj = OperationsCouncilReport()
        assert obj.ai_change_review is None
        assert obj.monthly_operational_review is None
        assert obj.governance_drift_review is None
        assert obj.incident_adjudication is None
        assert obj.constitutional_override is None
        assert obj.council_decision is None
        assert obj.executive_review_schedule is None

    def test_overall_council_score_default(self) -> None:
        obj = OperationsCouncilReport()
        assert obj.overall_council_score == 0.0

    def test_summary_default(self) -> None:
        obj = OperationsCouncilReport()
        assert obj.summary == ""

    def test_version_attribute(self) -> None:
        obj = OperationsCouncilReport()
        assert obj.__version__ == "1.0.0"


# ---------------------------------------------------------------------------
# Component tests
# ---------------------------------------------------------------------------

class TestAIChangeReviewBoardComponent:
    def test_run_empty(self) -> None:
        board = AIChangeReviewBoard()
        result = board.run()
        assert result["review_id"].startswith("GOC-CR-")
        assert result["changes_reviewed"] == 0
        assert result["changes_approved"] == 0
        assert result["changes_rejected"] == 0
        assert result["review_decisions"] == []
        assert result["review_completeness"] == 0.0
        assert len(result["review_hash"]) == 64

    def test_run_custom(self) -> None:
        board = AIChangeReviewBoard()
        result = board.run({"changes_reviewed": 10, "changes_approved": 8, "changes_rejected": 1, "review_decisions": ["approved"]})
        assert result["changes_reviewed"] == 10
        assert result["review_completeness"] == 0.9

    def test_to_schema(self) -> None:
        board = AIChangeReviewBoard()
        result = board.run({"changes_reviewed": 5, "changes_approved": 5, "changes_rejected": 0})
        schema = board.to_schema(result)
        assert isinstance(schema, AIChangeReview)
        assert schema.changes_reviewed == 5
        assert schema.review_completeness == 1.0


class TestMonthlyOperationalReviewerComponent:
    def test_run_empty(self) -> None:
        reviewer = MonthlyOperationalReviewer()
        result = reviewer.run()
        assert result["review_id"].startswith("GOC-MO-")
        assert result["month_label"] == ""
        assert result["kpis_reviewed"] == 0
        assert result["kpi_pass_rate"] == 0.0
        assert len(result["monthly_hash"]) == 64

    def test_run_custom(self) -> None:
        reviewer = MonthlyOperationalReviewer()
        result = reviewer.run({"month_label": "2026-05", "kpis_reviewed": 10, "kpi_pass_rate": 0.9, "review_findings": ["on track"]})
        assert result["month_label"] == "2026-05"
        assert result["kpi_pass_rate"] == 0.9

    def test_to_schema(self) -> None:
        reviewer = MonthlyOperationalReviewer()
        result = reviewer.run({"month_label": "2026-05", "kpis_reviewed": 10, "kpi_pass_rate": 0.8})
        schema = reviewer.to_schema(result)
        assert isinstance(schema, MonthlyOperationalReview)
        assert schema.kpi_pass_rate == 0.8


class TestGovernanceDriftReviewerComponent:
    def test_run_empty(self) -> None:
        reviewer = GovernanceDriftReviewer()
        result = reviewer.run()
        assert result["drift_id"].startswith("GOC-GD-")
        assert result["drift_detected"] is False
        assert result["drift_magnitude"] == 0.0
        assert result["policy_deviations"] == 0
        assert len(result["drift_hash"]) == 64

    def test_run_custom(self) -> None:
        reviewer = GovernanceDriftReviewer()
        result = reviewer.run({"drift_detected": True, "drift_magnitude": 0.4, "policy_deviations": 2, "drift_evidence": ["deviation1"]})
        assert result["drift_detected"] is True
        assert result["drift_magnitude"] == 0.4
        assert result["policy_deviations"] == 2

    def test_to_schema(self) -> None:
        reviewer = GovernanceDriftReviewer()
        result = reviewer.run({"drift_detected": True, "drift_magnitude": 0.3})
        schema = reviewer.to_schema(result)
        assert isinstance(schema, GovernanceDriftReview)
        assert schema.drift_magnitude == 0.3


class TestIncidentAdjudicationEngineComponent:
    def test_run_empty(self) -> None:
        engine = IncidentAdjudicationEngine()
        result = engine.run()
        assert result["adjudication_id"].startswith("GOC-IA-")
        assert result["incidents_adjudicated"] == 0
        assert result["adjudication_accuracy"] == 0.0
        assert len(result["ruling_hash"]) == 64

    def test_run_custom(self) -> None:
        engine = IncidentAdjudicationEngine()
        result = engine.run({"incidents_adjudicated": 10, "adjudication_accuracy": 0.95, "adjudication_rulings": ["upheld"], "appeals_filed": 1})
        assert result["incidents_adjudicated"] == 10
        assert result["adjudication_accuracy"] == 0.95
        assert result["appeals_filed"] == 1

    def test_to_schema(self) -> None:
        engine = IncidentAdjudicationEngine()
        result = engine.run({"incidents_adjudicated": 5, "adjudication_accuracy": 0.88})
        schema = engine.to_schema(result)
        assert isinstance(schema, IncidentAdjudication)
        assert schema.adjudication_accuracy == 0.88


class TestConstitutionalOverrideTrackerComponent:
    def test_run_empty(self) -> None:
        tracker = ConstitutionalOverrideTracker()
        result = tracker.run()
        assert result["override_id"].startswith("GOC-CO-")
        assert result["overrides_requested"] == 0
        assert result["overrides_granted"] == 0
        assert result["executive_signoff"] is False
        assert len(result["override_hash"]) == 64

    def test_run_custom(self) -> None:
        tracker = ConstitutionalOverrideTracker()
        result = tracker.run({"overrides_requested": 5, "overrides_granted": 3, "override_rationale": ["critical"], "executive_signoff": True})
        assert result["overrides_requested"] == 5
        assert result["overrides_granted"] == 3
        assert result["executive_signoff"] is True

    def test_to_schema(self) -> None:
        tracker = ConstitutionalOverrideTracker()
        result = tracker.run({"overrides_requested": 2, "overrides_granted": 2, "executive_signoff": True})
        schema = tracker.to_schema(result)
        assert isinstance(schema, ConstitutionalOverride)
        assert schema.overrides_granted == 2


class TestCouncilDecisionRecorderComponent:
    def test_run_empty(self) -> None:
        recorder = CouncilDecisionRecorder()
        result = recorder.run()
        assert result["decision_id"].startswith("GOC-CD-")
        assert result["decisions_made"] == 0
        assert result["unanimous_decisions"] == 0
        assert result["dissenting_opinions"] == 0
        assert result["immutable_record"] is True
        assert len(result["decision_hash"]) == 64

    def test_run_custom(self) -> None:
        recorder = CouncilDecisionRecorder()
        result = recorder.run({"decisions_made": 10, "unanimous_decisions": 8, "dissenting_opinions": 2, "immutable_record": True})
        assert result["decisions_made"] == 10
        assert result["unanimous_decisions"] == 8
        assert result["dissenting_opinions"] == 2

    def test_to_schema(self) -> None:
        recorder = CouncilDecisionRecorder()
        result = recorder.run({"decisions_made": 5, "unanimous_decisions": 5, "dissenting_opinions": 0})
        schema = recorder.to_schema(result)
        assert isinstance(schema, CouncilDecision)
        assert schema.immutable_record is True


class TestExecutiveReviewSchedulerComponent:
    def test_run_empty(self) -> None:
        scheduler = ExecutiveReviewScheduler()
        result = scheduler.run()
        assert result["schedule_id"].startswith("GOC-ER-")
        assert result["scheduled_reviews"] == 0
        assert result["reviews_completed"] == 0
        assert result["compliance_score"] == 0.0
        assert len(result["schedule_hash"]) == 64

    def test_run_custom(self) -> None:
        scheduler = ExecutiveReviewScheduler()
        result = scheduler.run({"scheduled_reviews": 12, "reviews_completed": 10, "upcoming_deadlines": ["2026-06-15"], "compliance_score": 0.83})
        assert result["scheduled_reviews"] == 12
        assert result["reviews_completed"] == 10
        assert result["compliance_score"] == 0.83

    def test_run_compliance_auto_compute(self) -> None:
        scheduler = ExecutiveReviewScheduler()
        result = scheduler.run({"scheduled_reviews": 10, "reviews_completed": 7})
        assert result["compliance_score"] == 0.7

    def test_to_schema(self) -> None:
        scheduler = ExecutiveReviewScheduler()
        result = scheduler.run({"scheduled_reviews": 8, "reviews_completed": 8, "compliance_score": 1.0})
        schema = scheduler.to_schema(result)
        assert isinstance(schema, ExecutiveReviewSchedule)
        assert schema.compliance_score == 1.0


# ---------------------------------------------------------------------------
# Engine tests
# ---------------------------------------------------------------------------

class TestOperationsCouncilEngine:
    def test_singleton(self) -> None:
        OperationsCouncilEngine.reset_instance()
        e1 = OperationsCouncilEngine.get_instance()
        e2 = OperationsCouncilEngine.get_instance()
        assert e1 is e2

    def test_reset_instance(self) -> None:
        OperationsCouncilEngine.reset_instance()
        e1 = OperationsCouncilEngine.get_instance()
        OperationsCouncilEngine.reset_instance()
        e2 = OperationsCouncilEngine.get_instance()
        assert e1 is not e2

    def test_thread_safety(self) -> None:
        OperationsCouncilEngine.reset_instance()
        instances: list[OperationsCouncilEngine] = []
        barrier = threading.Barrier(5)

        def _get() -> None:
            barrier.wait()
            instances.append(OperationsCouncilEngine.get_instance())

        threads = [threading.Thread(target=_get) for _ in range(5)]
        for t in threads:
            t.start()
        for t in threads:
            t.join()

        first = instances[0]
        for inst in instances[1:]:
            assert inst is first

    def test_assess_empty(self) -> None:
        OperationsCouncilEngine.reset_instance()
        engine = OperationsCouncilEngine.get_instance()
        report = engine.assess({})
        assert isinstance(report, OperationsCouncilReport)
        assert report.overall_council_score == 0.2  # (0 + 0 + 1.0 + 0 + 0) / 5

    def test_assess_full(self) -> None:
        OperationsCouncilEngine.reset_instance()
        engine = OperationsCouncilEngine.get_instance()
        report = engine.assess({
            "ai_change_review": {"changes_reviewed": 10, "changes_approved": 9, "changes_rejected": 1},
            "monthly_operational_review": {"month_label": "2026-05", "kpis_reviewed": 20, "kpi_pass_rate": 0.95},
            "governance_drift_review": {"drift_detected": True, "drift_magnitude": 0.1, "policy_deviations": 1},
            "incident_adjudication": {"incidents_adjudicated": 8, "adjudication_accuracy": 0.92},
            "constitutional_override": {"overrides_requested": 2, "overrides_granted": 1, "executive_signoff": True},
            "council_decision": {"decisions_made": 6, "unanimous_decisions": 5, "dissenting_opinions": 1},
            "executive_review_schedule": {"scheduled_reviews": 10, "reviews_completed": 9, "compliance_score": 0.9},
        })
        assert report.ai_change_review is not None
        assert report.monthly_operational_review is not None
        assert report.governance_drift_review is not None
        assert report.incident_adjudication is not None
        assert report.constitutional_override is not None
        assert report.council_decision is not None
        assert report.executive_review_schedule is not None
        # Expected: (1.0 + 0.95 + (1-0.1) + 0.92 + 0.9) / 5 = (1.0+0.95+0.9+0.92+0.9)/5 = 0.934
        assert report.overall_council_score == pytest.approx(0.934, abs=0.001)

    def test_report_id_format(self) -> None:
        OperationsCouncilEngine.reset_instance()
        engine = OperationsCouncilEngine.get_instance()
        report = engine.assess({})
        parts = report.report_id.split("-")
        assert parts[0] == "GOC"
        assert len(parts) == 4
        assert len(parts[1]) == 8  # YYYYMMDD
        assert len(parts[2]) == 6  # HHMMSS
        assert len(parts[3]) == 8  # 8hex

    def test_engine_determinism(self) -> None:
        OperationsCouncilEngine.reset_instance()
        engine1 = OperationsCouncilEngine.get_instance()
        data = {
            "ai_change_review": {"changes_reviewed": 5, "changes_approved": 5, "changes_rejected": 0},
            "monthly_operational_review": {"month_label": "2026-01", "kpis_reviewed": 10, "kpi_pass_rate": 1.0},
            "governance_drift_review": {"drift_detected": False, "drift_magnitude": 0.0},
            "incident_adjudication": {"incidents_adjudicated": 3, "adjudication_accuracy": 1.0},
            "executive_review_schedule": {"scheduled_reviews": 5, "reviews_completed": 5, "compliance_score": 1.0},
        }
        report1 = engine1.assess(data)

        OperationsCouncilEngine.reset_instance()
        engine2 = OperationsCouncilEngine.get_instance()
        report2 = engine2.assess(data)

        assert report1.overall_council_score == report2.overall_council_score
        assert report1.ai_change_review.review_hash == report2.ai_change_review.review_hash
        assert report1.council_decision.decision_hash == report2.council_decision.decision_hash


# ---------------------------------------------------------------------------
# Reporter tests
# ---------------------------------------------------------------------------

class TestOperationsCouncilReporter:
    @pytest.fixture(autouse=True)
    def setup(self) -> None:
        OperationsCouncilEngine.reset_instance()
        engine = OperationsCouncilEngine.get_instance()
        self.report = engine.assess({
            "ai_change_review": {"changes_reviewed": 10, "changes_approved": 10, "changes_rejected": 0},
            "monthly_operational_review": {"month_label": "2026-05", "kpis_reviewed": 15, "kpi_pass_rate": 1.0},
            "governance_drift_review": {"drift_detected": False, "drift_magnitude": 0.0},
            "incident_adjudication": {"incidents_adjudicated": 5, "adjudication_accuracy": 1.0},
            "constitutional_override": {"overrides_requested": 0, "overrides_granted": 0, "executive_signoff": True},
            "council_decision": {"decisions_made": 3, "unanimous_decisions": 3, "dissenting_opinions": 0},
            "executive_review_schedule": {"scheduled_reviews": 4, "reviews_completed": 4, "compliance_score": 1.0},
        })

    def test_export_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = OperationsCouncilReporter(output_dir=tmpdir)
            path = reporter.export_json(self.report)
            assert os.path.exists(path)
            assert path.endswith(".json")
            with open(path, "r") as f:
                content = json.load(f)
            assert content["report_id"].startswith("GOC-")
            assert "ai_change_review" in content
            assert "monthly_operational_review" in content

    def test_export_markdown(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = OperationsCouncilReporter(output_dir=tmpdir)
            path = reporter.export_markdown(self.report)
            assert os.path.exists(path)
            assert path.endswith(".md")
            with open(path, "r") as f:
                content = f.read()
            assert "# OperationsCouncil Simulation Report" in content
            assert self.report.report_id in content

    def test_export_html(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = OperationsCouncilReporter(output_dir=tmpdir)
            path = reporter.export_html(self.report)
            assert os.path.exists(path)
            assert path.endswith(".html")
            with open(path, "r") as f:
                content = f.read()
            assert "<h1>OperationsCouncil Simulation Report</h1>" in content
            assert self.report.report_id in content

    def test_export_json_custom_path(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            reporter = OperationsCouncilReporter()
            custom_path = os.path.join(tmpdir, "custom_report.json")
            path = reporter.export_json(self.report, filepath=custom_path)
            assert path == custom_path
            assert os.path.exists(custom_path)


# ---------------------------------------------------------------------------
# Domain-specific tests
# ---------------------------------------------------------------------------

class TestCouncilDecisionImmutability:
    def test_hash_uses_sha256(self) -> None:
        recorder = CouncilDecisionRecorder()
        result = recorder.run({"decisions_made": 5, "unanimous_decisions": 5, "dissenting_opinions": 0})
        h = result["decision_hash"]
        # SHA-256 produces 64 hex chars
        assert len(h) == 64
        # Verify it's valid hex
        int(h, 16)

    def test_immutable_record_flag(self) -> None:
        recorder = CouncilDecisionRecorder()
        result = recorder.run()
        assert result["immutable_record"] is True

    def test_hash_changes_with_data(self) -> None:
        recorder = CouncilDecisionRecorder()
        r1 = recorder.run({"decisions_made": 1})
        r2 = recorder.run({"decisions_made": 2})
        assert r1["decision_hash"] != r2["decision_hash"]


class TestDriftDetection:
    def test_drift_not_detected_by_default(self) -> None:
        reviewer = GovernanceDriftReviewer()
        result = reviewer.run()
        assert result["drift_detected"] is False

    def test_drift_detected_with_evidence(self) -> None:
        reviewer = GovernanceDriftReviewer()
        result = reviewer.run({"drift_detected": True, "drift_magnitude": 0.7, "drift_evidence": ["policy A violated", "policy B violated"]})
        assert result["drift_detected"] is True
        assert result["drift_magnitude"] == 0.7
        assert len(result["drift_evidence"]) == 2

    def test_drift_hash_consistent(self) -> None:
        reviewer = GovernanceDriftReviewer()
        data = {"drift_id": "GOC-GD-deadbeef", "drift_detected": True, "drift_magnitude": 0.5, "policy_deviations": 2}
        r1 = reviewer.run(data)
        r2 = reviewer.run(data)
        assert r1["drift_hash"] == r2["drift_hash"]


class TestIncidentAdjudicationAccuracy:
    def test_accuracy_bounds(self) -> None:
        engine = IncidentAdjudicationEngine()
        result = engine.run({"incidents_adjudicated": 10, "adjudication_accuracy": 0.95})
        assert 0 <= result["adjudication_accuracy"] <= 1

    def test_accuracy_zero_when_no_incidents(self) -> None:
        engine = IncidentAdjudicationEngine()
        result = engine.run()
        assert result["adjudication_accuracy"] == 0.0

    def test_rulings_stored(self) -> None:
        engine = IncidentAdjudicationEngine()
        result = engine.run({"adjudication_rulings": ["upheld", "overturned", "upheld"]})
        assert len(result["adjudication_rulings"]) == 3


class TestConstitutionalOverrideTracking:
    def test_override_not_granted_exceeding_requested(self) -> None:
        tracker = ConstitutionalOverrideTracker()
        result = tracker.run({"overrides_requested": 3, "overrides_granted": 2})
        assert result["overrides_granted"] <= result["overrides_requested"]

    def test_executive_signoff_required(self) -> None:
        tracker = ConstitutionalOverrideTracker()
        result = tracker.run({"executive_signoff": True})
        assert result["executive_signoff"] is True

    def test_rationale_recorded(self) -> None:
        tracker = ConstitutionalOverrideTracker()
        result = tracker.run({"override_rationale": ["emergency fix", "security patch"]})
        assert result["override_rationale"] == ["emergency fix", "security patch"]


class TestMonthlyReviewKPIs:
    def test_kpi_pass_rate_range(self) -> None:
        reviewer = MonthlyOperationalReviewer()
        result = reviewer.run({"kpis_reviewed": 50, "kpi_pass_rate": 0.88})
        assert 0 <= result["kpi_pass_rate"] <= 1

    def test_zero_kpis_defaults(self) -> None:
        reviewer = MonthlyOperationalReviewer()
        result = reviewer.run()
        assert result["kpis_reviewed"] == 0
        assert result["kpi_pass_rate"] == 0.0

    def test_findings_recorded(self) -> None:
        reviewer = MonthlyOperationalReviewer()
        result = reviewer.run({"review_findings": ["KPI A below target", "KPI B on track"]})
        assert len(result["review_findings"]) == 2


class TestExecutiveReviewScheduling:
    def test_compliance_score_range(self) -> None:
        scheduler = ExecutiveReviewScheduler()
        result = scheduler.run({"scheduled_reviews": 10, "reviews_completed": 5})
        assert 0 <= result["compliance_score"] <= 1

    def test_deadlines_recorded(self) -> None:
        scheduler = ExecutiveReviewScheduler()
        result = scheduler.run({"upcoming_deadlines": ["2026-06-01", "2026-07-15"]})
        assert len(result["upcoming_deadlines"]) == 2

    def test_full_compliance(self) -> None:
        scheduler = ExecutiveReviewScheduler()
        result = scheduler.run({"scheduled_reviews": 8, "reviews_completed": 8})
        assert result["compliance_score"] == 1.0


class TestPrefix:
    def test_prefix_is_goc(self) -> None:
        assert PREFIX == "GOC"

    def test_all_ids_have_goc_prefix(self) -> None:
        assert AIChangeReview().review_id.startswith("GOC")
        assert MonthlyOperationalReview().review_id.startswith("GOC")
        assert GovernanceDriftReview().drift_id.startswith("GOC")
        assert IncidentAdjudication().adjudication_id.startswith("GOC")
        assert ConstitutionalOverride().override_id.startswith("GOC")
        assert CouncilDecision().decision_id.startswith("GOC")
        assert ExecutiveReviewSchedule().schedule_id.startswith("GOC")
        assert OperationsCouncilReport().report_id.startswith("GOC")


class TestListIsolation:
    def test_review_decisions_isolated(self) -> None:
        obj = AIChangeReview(review_decisions=["d1"])
        obj.review_decisions.append("d2")
        obj2 = AIChangeReview()
        assert obj2.review_decisions == []

    def test_drift_evidence_isolated(self) -> None:
        obj = GovernanceDriftReview(drift_evidence=["e1"])
        obj.drift_evidence.append("e2")
        obj2 = GovernanceDriftReview()
        assert obj2.drift_evidence == []

    def test_adjudication_rulings_isolated(self) -> None:
        obj = IncidentAdjudication(adjudication_rulings=["r1"])
        obj.adjudication_rulings.append("r2")
        obj2 = IncidentAdjudication()
        assert obj2.adjudication_rulings == []

    def test_upcoming_deadlines_isolated(self) -> None:
        obj = ExecutiveReviewSchedule(upcoming_deadlines=["2026-01-01"])
        obj.upcoming_deadlines.append("2026-02-01")
        obj2 = ExecutiveReviewSchedule()
        assert obj2.upcoming_deadlines == []
