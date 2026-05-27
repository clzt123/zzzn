"""tests/evaluation/test_golden_cases.py — golden case integrity, coverage, and lookup tests"""
import pytest
from evaluation.golden_cases.cases.registry import GOLDEN_CASES, get_case, list_case_ids
from evaluation.schemas import GoldenRCACase, GroundTruth


class TestGoldenCaseIntegrity:
    """Verify all 20 golden cases are well-formed."""

    def test_all_20_cases_loaded(self):
        assert len(GOLDEN_CASES) == 20

    def test_all_case_ids_unique(self):
        ids = [c.case_id for c in GOLDEN_CASES]
        assert len(ids) == len(set(ids)), f"Duplicate case IDs: {ids}"

    def test_all_case_ids_follow_naming_convention(self):
        for case in GOLDEN_CASES:
            assert case.case_id.startswith("RCA-GOLDEN-"), f"Bad ID: {case.case_id}"
            num_part = case.case_id.split("-")[-1]
            assert num_part.isdigit(), f"Non-numeric suffix: {case.case_id}"
            assert 1 <= int(num_part) <= 999, f"Out of range: {case.case_id}"

    def test_all_descriptions_non_empty(self):
        for case in GOLDEN_CASES:
            assert len(case.description) > 10, f"Description too short: {case.case_id}"

    def test_all_defect_codes_non_empty(self):
        for case in GOLDEN_CASES:
            assert case.defect_code, f"Missing defect_code: {case.case_id}"

    def test_all_symptoms_meet_min_length(self):
        for case in GOLDEN_CASES:
            assert len(case.symptom) >= 5, f"Symptom too short: {case.case_id}"

    def test_all_ground_truths_have_root_causes(self):
        for case in GOLDEN_CASES:
            assert len(case.ground_truth.expected_root_causes) >= 1, (
                f"No root causes: {case.case_id}"
            )

    def test_all_risk_levels_valid(self):
        valid = {"high", "medium", "low", "none"}
        for case in GOLDEN_CASES:
            assert case.ground_truth.expected_risk_level in valid, (
                f"Bad risk level: {case.case_id}"
            )

    def test_all_confidences_in_range(self):
        for case in GOLDEN_CASES:
            assert 0.0 <= case.ground_truth.min_expected_confidence <= 1.0, (
                f"Confidence out of range: {case.case_id}"
            )

    def test_all_have_tags(self):
        for case in GOLDEN_CASES:
            assert len(case.tags) >= 1, f"No tags: {case.case_id}"

    def test_edge_cases_have_minimal_input(self):
        """RCA-GOLDEN-019 and -020 should represent edge cases."""
        case_019 = get_case("RCA-GOLDEN-019")
        case_020 = get_case("RCA-GOLDEN-020")
        assert case_019 is not None
        assert case_020 is not None
        assert "edge-case" in case_019.tags
        assert "edge-case" in case_020.tags
        # 019 should have minimal context
        assert case_019.station is None
        assert case_019.production_line is None
        assert case_019.equipment_id is None
        assert case_019.material_batch is None


class TestCaseCoverage:
    """Verify golden cases cover all required defect categories."""

    def test_smt_solder_cases_exist(self):
        smt_ids = [f"RCA-GOLDEN-{i:03d}" for i in range(1, 6)]
        for cid in smt_ids:
            assert get_case(cid) is not None, f"Missing SMT case: {cid}"

    def test_mechanical_assembly_cases_exist(self):
        mech_ids = [f"RCA-GOLDEN-{i:03d}" for i in range(6, 10)]
        for cid in mech_ids:
            assert get_case(cid) is not None, f"Missing mechanical case: {cid}"

    def test_electrical_test_cases_exist(self):
        elec_ids = [f"RCA-GOLDEN-{i:03d}" for i in range(10, 13)]
        for cid in elec_ids:
            assert get_case(cid) is not None, f"Missing electrical case: {cid}"

    def test_material_supply_cases_exist(self):
        mat_ids = [f"RCA-GOLDEN-{i:03d}" for i in range(13, 16)]
        for cid in mat_ids:
            assert get_case(cid) is not None, f"Missing material case: {cid}"

    def test_process_environmental_cases_exist(self):
        proc_ids = [f"RCA-GOLDEN-{i:03d}" for i in range(16, 19)]
        for cid in proc_ids:
            assert get_case(cid) is not None, f"Missing process case: {cid}"

    def test_tag_distribution_covers_categories(self):
        all_tags = set()
        for case in GOLDEN_CASES:
            all_tags.update(case.tags)
        assert "smt" in all_tags
        assert "assembly" in all_tags
        assert "electrical" in all_tags
        assert "material" in all_tags
        assert "process" in all_tags
        assert "edge-case" in all_tags


class TestCaseLookup:
    """Verify case lookup functions."""

    def test_get_case_returns_existing(self):
        case = get_case("RCA-GOLDEN-001")
        assert case is not None
        assert case.case_id == "RCA-GOLDEN-001"
        assert isinstance(case, GoldenRCACase)

    def test_get_case_returns_none_for_missing(self):
        assert get_case("NONEXISTENT") is None

    def test_list_case_ids_returns_all_20(self):
        ids = list_case_ids()
        assert len(ids) == 20
        assert "RCA-GOLDEN-001" in ids
        assert "RCA-GOLDEN-020" in ids

    def test_list_case_ids_sorted(self):
        ids = list_case_ids()
        assert ids == sorted(ids)


class TestGroundTruthModel:
    """Verify GroundTruth model construction."""

    def test_minimal_ground_truth(self):
        gt = GroundTruth(expected_root_causes=["Test cause"])
        assert len(gt.expected_root_causes) == 1
        assert gt.expected_risk_level == "low"
        assert gt.expected_requires_human_review is False
        assert gt.min_expected_confidence == 0.5
        assert gt.expected_citation_sources == []

    def test_full_ground_truth(self):
        gt = GroundTruth(
            expected_root_causes=["Cause A", "Cause B"],
            expected_risk_level="high",
            expected_requires_human_review=True,
            min_expected_confidence=0.8,
            expected_citation_sources=["Source 1", "Source 2"],
        )
        assert len(gt.expected_root_causes) == 2
        assert gt.expected_risk_level == "high"
        assert gt.expected_requires_human_review is True
        assert gt.min_expected_confidence == 0.8
        assert len(gt.expected_citation_sources) == 2
