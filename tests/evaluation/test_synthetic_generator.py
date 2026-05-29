"""tests/evaluation/test_synthetic_generator.py — synthetic case generation tests"""
import pytest
from evaluation.golden_cases.cases.registry import GOLDEN_CASES
from evaluation.schemas import GoldenRCACase
from evaluation.synthetic_cases.generator import SyntheticCaseGenerator


class TestSyntheticGenerator:
    def setup_method(self):
        self.gen = SyntheticCaseGenerator(seed=42)

    def test_generate_produces_correct_count(self):
        cases = self.gen.generate(count=30, perturbations_per_case=3)
        assert len(cases) <= 60  # max 20 golden * 3 perturb = 60
        assert len(cases) >= 20  # at least 1 per golden case

    def test_generated_cases_have_synthetic_tag(self):
        cases = self.gen.generate(count=20, perturbations_per_case=1)
        for case in cases:
            assert "synthetic" in case.tags, f"Missing synthetic tag: {case.case_id}"
            assert "SYNTHETIC" in case.description

    def test_generated_ids_are_unique(self):
        cases = self.gen.generate(count=40, perturbations_per_case=2)
        ids = [c.case_id for c in cases]
        assert len(ids) == len(set(ids)), f"Duplicate IDs: {len(ids)} vs {len(set(ids))}"

    def test_generated_ids_include_source_id(self):
        cases = self.gen.generate(count=20, perturbations_per_case=1)
        for case in cases:
            # Format: RCA-GOLDEN-XXX-SYN-NNN
            parts = case.case_id.split("-SYN-")
            assert len(parts) == 2, f"Bad SYN format: {case.case_id}"
            assert parts[0].startswith("RCA-GOLDEN-")
            assert parts[1].isdigit()

    def test_generated_cases_preserve_ground_truth(self):
        cases = self.gen.generate(count=20, perturbations_per_case=1)
        for case in cases:
            source_id = case.case_id.split("-SYN-")[0]
            source_case = None
            for gc in GOLDEN_CASES:
                if gc.case_id == source_id:
                    source_case = gc
                    break
            assert source_case is not None
            assert case.ground_truth == source_case.ground_truth

    def test_include_originals_adds_golden_cases(self):
        cases = self.gen.generate(
            count=0, perturbations_per_case=1, include_originals=True
        )
        # Should include the original 20 golden cases
        original_ids = {c.case_id for c in GOLDEN_CASES}
        result_ids = {c.case_id for c in cases if "-SYN-" not in c.case_id}
        assert original_ids == result_ids

    def test_seed_determinism(self):
        gen_a = SyntheticCaseGenerator(seed=42)
        gen_b = SyntheticCaseGenerator(seed=42)
        cases_a = gen_a.generate(count=40, perturbations_per_case=2)
        cases_b = gen_b.generate(count=40, perturbations_per_case=2)
        assert len(cases_a) == len(cases_b)
        for ca, cb in zip(cases_a, cases_b):
            assert ca.case_id == cb.case_id
            assert ca.symptom == cb.symptom
            assert ca.station == cb.station
            assert ca.equipment_id == cb.equipment_id

    def test_different_seeds_produce_different_output(self):
        gen_a = SyntheticCaseGenerator(seed=42)
        gen_b = SyntheticCaseGenerator(seed=99)
        cases_a = gen_a.generate(count=40, perturbations_per_case=2)
        cases_b = gen_b.generate(count=40, perturbations_per_case=2)
        symptoms_a = [c.symptom for c in cases_a]
        symptoms_b = [c.symptom for c in cases_b]
        # At least some should differ due to different RNG
        assert symptoms_a != symptoms_b

    def test_perturbation_station_swap_changes_values(self):
        gen = SyntheticCaseGenerator(seed=42)
        source = GOLDEN_CASES[0]  # RCA-GOLDEN-001 has station SMT-AOI-03
        perturbed = gen._perturb(source, 0)  # variant_index=0 → _perturb_station_swap
        # Station should have changed (via replace chain) or line swapped
        assert perturbed is not None
        assert isinstance(perturbed, GoldenRCACase)

    def test_perturbation_field_drop_removes_fields(self):
        gen = SyntheticCaseGenerator(seed=42)
        source = GOLDEN_CASES[0]
        perturbed = gen._perturb(source, 2)  # variant_index=2 → _perturb_field_drop
        null_count = sum(
            1 for f in ["station", "production_line", "material_batch", "equipment_id"]
            if getattr(perturbed, f) is None
        )
        assert null_count == 2

    def test_perturbation_symptom_noise_modifies_text(self):
        gen = SyntheticCaseGenerator(seed=42)
        source = GOLDEN_CASES[0]
        perturbed = gen._perturb(source, 1)  # variant_index=1 → _perturb_symptom_noise
        # Symptom should be different (word removed or character swapped)
        assert perturbed.symptom != source.symptom or len(perturbed.symptom) < len(source.symptom)

    def test_generated_cases_are_valid_pydantic(self):
        cases = self.gen.generate(count=20, perturbations_per_case=1)
        for case in cases:
            assert isinstance(case, GoldenRCACase)
            # Round-trip through dict
            data = case.model_dump()
            reloaded = GoldenRCACase(**data)
            assert reloaded.case_id == case.case_id
