from __future__ import annotations

"""PolicySimulationVerifier — deterministic policy simulation and verification."""

import hashlib
from typing import Any

from evolution.policy_evolution.schemas import PolicySimulationRun


class PolicySimulationVerifier:
    """Runs deterministic policy simulations to verify behavior before deployment.

    Executes policies against provided scenarios and computes pass rates
    with edge case detection for thorough coverage analysis.
    """

    def run(self, data: dict[str, Any] | None = None) -> dict[str, Any]:
        """Execute a deterministic policy simulation.

        Parameters
        ----------
        data : dict | None
            Expected keys:
            - policy_under_test (str)
            - simulation_scenarios (list[str])
            - pass_rate (float, optional)
            - edge_cases_found (int, optional)
            - simulation_id (str, optional)

        Returns
        -------
        dict[str, Any]
        """
        if data is None:
            data = {}

        policy_under_test: str = str(data.get("policy_under_test", ""))
        simulation_scenarios: list[str] = list(data.get("simulation_scenarios", []))
        pass_rate: float = float(data.get("pass_rate", 0.0))
        edge_cases_found: int = int(data.get("edge_cases_found", 0))

        # If pass_rate not provided, simulate based on scenarios
        if pass_rate == 0.0 and simulation_scenarios:
            pass_rate = self._simulate_scenarios(policy_under_test, simulation_scenarios)

        # If edge_cases_found not provided, detect from scenarios
        if edge_cases_found == 0 and simulation_scenarios:
            edge_cases_found = self._detect_edge_cases(simulation_scenarios)

        # SHA-256 hash of simulation data (deterministic)
        hash_input = f"{policy_under_test}|{'|'.join(sorted(simulation_scenarios))}|{pass_rate:.4f}|{edge_cases_found}"
        simulation_hash = hashlib.sha256(hash_input.encode("utf-8")).hexdigest()

        result: dict[str, Any] = {
            "simulation_id": data.get("simulation_id", ""),
            "policy_under_test": policy_under_test,
            "simulation_scenarios": simulation_scenarios,
            "pass_rate": round(pass_rate, 4),
            "edge_cases_found": edge_cases_found,
            "simulation_hash": simulation_hash,
        }
        return result

    @staticmethod
    def _simulate_scenarios(policy: str, scenarios: list[str]) -> float:
        """Deterministic simulation: score based on scenario complexity and policy coverage."""
        if not scenarios:
            return 0.0

        policy_words = set(policy.lower().split())
        passed = 0
        for scenario in scenarios:
            scenario_words = set(scenario.lower().split())
            if not scenario_words:
                continue
            # A scenario "passes" if the policy has coverage for its terms
            coverage = len(policy_words & scenario_words) / len(scenario_words)
            if coverage >= 0.5:
                passed += 1

        return round(passed / len(scenarios), 4)

    @staticmethod
    def _detect_edge_cases(scenarios: list[str]) -> int:
        """Detect edge cases: scenarios with extreme or boundary characteristics."""
        edge_count = 0
        for scenario in scenarios:
            lower = scenario.lower()
            # Edge case indicators: boundary conditions, extremes, empty/edge/boundary/border
            edge_keywords = {"edge", "boundary", "border", "extreme", "maximum",
                             "minimum", "empty", "null", "none", "overflow", "zero",
                             "infinite", "negative", "concurrent", "timeout"}
            if any(kw in lower for kw in edge_keywords):
                edge_count += 1
        return edge_count

    def to_schema(self, result: dict[str, Any]) -> PolicySimulationRun:
        """Convert a result dict into a PolicySimulationRun model."""
        return PolicySimulationRun(
            simulation_id=result.get("simulation_id", ""),
            policy_under_test=result.get("policy_under_test", ""),
            simulation_scenarios=result.get("simulation_scenarios", []),
            pass_rate=result.get("pass_rate", 0.0),
            edge_cases_found=result.get("edge_cases_found", 0),
            simulation_hash=result.get("simulation_hash", ""),
        )
