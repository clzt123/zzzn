"""ConstitutionalMutationSimulator — simulates constitutional mutations with rollback hashes."""
from __future__ import annotations

import hashlib
import random
from typing import Any

from constitutional.evolution.schemas import ConstitutionalMutationSimulation


class ConstitutionalMutationSimulator:
    """Simulates mutations on constitutional text and computes impact scores.

    Generates SHA-256 rollback hashes so every mutation is verifiably reversible.
    """

    _MUTATION_TYPES: list[str] = [
        "point",
        "insertion",
        "deletion",
        "substitution",
        "transposition",
        "inversion",
    ]

    def simulate(self, data: dict[str, Any]) -> dict[str, Any]:
        """Simulate a constitutional mutation.

        Parameters
        ----------
        data : dict
            Expected keys:
            - target (str) — the constitutional text to mutate
            - mutation_type (str, default "point") — type of mutation
            - seed (int, optional) — random seed for reproducibility

        Returns
        -------
        dict[str, Any]
        """
        target: str = str(data.get("target", ""))
        mutation_type: str = str(data.get("mutation_type", "point"))
        seed: int | None = data.get("seed")

        if seed is not None:
            random.seed(seed)

        # Validate mutation type
        if mutation_type not in self._MUTATION_TYPES:
            mutation_type = "point"

        # Apply mutation to produce mutated text
        mutated_text: str = self._apply_mutation(target, mutation_type)

        # Compute impact score based on how much the text changed
        impact_score: float = self._compute_impact(target, mutated_text)

        # Generate rollback hash from original text
        rollback_hash: str = hashlib.sha256(
            target.encode("utf-8")
        ).hexdigest()

        result = {
            "mutation_id": data.get("mutation_id", ""),
            "mutation_type": mutation_type,
            "mutation_target": mutated_text[:200],
            "mutation_impact_score": impact_score,
            "rollback_hash": rollback_hash,
            "_original_text": target,
            "_mutated_text": mutated_text,
        }
        return result

    def to_schema(self, result: dict[str, Any]) -> ConstitutionalMutationSimulation:
        """Convert a result dict into a ConstitutionalMutationSimulation model."""
        schema_data = {k: v for k, v in result.items() if not k.startswith("_")}
        return ConstitutionalMutationSimulation(**schema_data)

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _apply_mutation(self, text: str, mutation_type: str) -> str:
        """Apply the specified mutation type to the text."""
        if not text:
            return text

        chars: list[str] = list(text)
        idx = random.randint(0, len(chars) - 1)

        if mutation_type == "point":
            # Replace a single character
            chars[idx] = chr(random.randint(97, 122))
        elif mutation_type == "insertion":
            # Insert a random character at idx
            chars.insert(idx, chr(random.randint(97, 122)))
        elif mutation_type == "deletion":
            # Delete a character if text is longer than 1
            if len(chars) > 1:
                del chars[idx]
        elif mutation_type == "substitution":
            # Replace a character with a different one guaranteed
            original = chars[idx]
            replacement = chr(random.randint(97, 122))
            while replacement == original and len(set(chars)) > 1:
                replacement = chr(random.randint(97, 122))
            chars[idx] = replacement
        elif mutation_type == "transposition":
            # Swap two adjacent characters
            if len(chars) > 1:
                idx2 = (idx + 1) % len(chars)
                chars[idx], chars[idx2] = chars[idx2], chars[idx]
        elif mutation_type == "inversion":
            # Invert a small substring
            start = random.randint(0, max(0, len(chars) - 2))
            end = random.randint(start + 1, min(start + 3, len(chars)))
            chars[start:end] = reversed(chars[start:end])

        return "".join(chars)

    def _compute_impact(self, original: str, mutated: str) -> float:
        """Compute the impact score by comparing original and mutated text."""
        if not original:
            return 0.0

        # Levenshtein-like distance normalized by length
        max_len = max(len(original), len(mutated))
        if max_len == 0:
            return 0.0

        # Simple diff: count differing positions
        diffs = 0
        for i in range(min(len(original), len(mutated))):
            if original[i] != mutated[i]:
                diffs += 1
        diffs += abs(len(original) - len(mutated))

        return round(min(1.0, diffs / max_len), 4)
