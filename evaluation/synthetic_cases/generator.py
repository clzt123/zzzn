"""evaluation/synthetic_cases/generator.py — generate variant RCA cases with controlled perturbation"""
from __future__ import annotations

import copy
import random

from evaluation.golden_cases.cases.registry import GOLDEN_CASES
from evaluation.schemas import GoldenRCACase


class SyntheticCaseGenerator:
    """Generate synthetic RCA test cases by perturbing golden cases.

    Perturbation types:
    - station_swap: replace station with similar station on different line
    - symptom_noise: add typos or word removal to symptom text
    - field_drop: remove optional fields (station, material_batch, etc.)
    - equipment_swap: replace equipment_id with different equipment
    - batch_vary: modify material_batch number

    Each perturbation preserves the ground truth so we can test
    whether the RCA pipeline is robust to input variations.
    """

    def __init__(self, seed: int = 42):
        self.rng = random.Random(seed)

    def generate(
        self,
        count: int = 30,
        perturbations_per_case: int = 2,
        include_originals: bool = False,
    ) -> list[GoldenRCACase]:
        """Generate synthetic cases by perturbing golden cases.

        Args:
            count: Target number of synthetic cases (approximate).
            perturbations_per_case: How many variants per golden case.
            include_originals: If True, include unmodified golden cases.

        Returns:
            List of GoldenRCACase instances (golden + synthetic).
        """
        cases: list[GoldenRCACase] = []
        if include_originals:
            cases.extend(GOLDEN_CASES)

        cases_per_source = max(1, count // len(GOLDEN_CASES))

        for golden in GOLDEN_CASES:
            for i in range(min(cases_per_source, perturbations_per_case)):
                variant = self._perturb(golden, i)
                variant_id = f"{golden.case_id}-SYN-{i:03d}"
                variant = GoldenRCACase(
                    case_id=variant_id,
                    description=f"[SYNTHETIC variant of {golden.case_id}] {golden.description}",
                    defect_code=golden.defect_code,
                    symptom=variant.symptom,
                    station=variant.station,
                    production_line=variant.production_line,
                    material_batch=variant.material_batch,
                    equipment_id=variant.equipment_id,
                    ground_truth=golden.ground_truth,
                    tags=golden.tags + ["synthetic"],
                )
                cases.append(variant)

        return cases

    def _perturb(self, case: GoldenRCACase, variant_index: int) -> GoldenRCACase:
        """Apply perturbation based on variant index (deterministic)."""
        perturbed = copy.deepcopy(case)

        perturbations = [
            self._perturb_station_swap,
            self._perturb_symptom_noise,
            self._perturb_field_drop,
            self._perturb_equipment_swap,
            self._perturb_batch_vary,
        ]
        perturbation_fn = perturbations[variant_index % len(perturbations)]
        return perturbation_fn(perturbed)

    def _perturb_station_swap(self, case: GoldenRCACase) -> GoldenRCACase:
        if case.station:
            case.station = case.station.replace("AOI-03", "AOI-01").replace("AOI-01", "AOI-02")
        case.production_line = "L3" if case.production_line == "L1" else "L1"
        return case

    def _perturb_symptom_noise(self, case: GoldenRCACase) -> GoldenRCACase:
        words = case.symptom.split()
        if len(words) > 10:
            drop_idx = self.rng.randint(0, len(words) - 1)
            words.pop(drop_idx)
            case.symptom = " ".join(words)
        if len(case.symptom) > 20 and self.rng.random() > 0.5:
            pos = self.rng.randint(0, len(case.symptom) - 2)
            case.symptom = case.symptom[:pos] + "x" + case.symptom[pos + 1:]
        return case

    def _perturb_field_drop(self, case: GoldenRCACase) -> GoldenRCACase:
        fields_to_drop = self.rng.sample(
            ["station", "production_line", "material_batch", "equipment_id"], k=2
        )
        for field in fields_to_drop:
            setattr(case, field, None)
        return case

    def _perturb_equipment_swap(self, case: GoldenRCACase) -> GoldenRCACase:
        if case.equipment_id:
            case.equipment_id = case.equipment_id[:-2] + str(self.rng.randint(10, 99)).zfill(2)
        return case

    def _perturb_batch_vary(self, case: GoldenRCACase) -> GoldenRCACase:
        if case.material_batch:
            parts = case.material_batch.rsplit("-", 1)
            if len(parts) == 2:
                new_num = str(int(parts[1]) + self.rng.randint(100, 999)).zfill(4)
                case.material_batch = f"{parts[0]}-{new_num}"
        return case
