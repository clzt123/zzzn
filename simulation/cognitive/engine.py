"""simulation/cognitive/engine — singleton cognitive simulation engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from simulation.cognitive.schemas import (
    CognitiveSimulationReport,
    EnterpriseReplay,
    GovernanceReplay,
    IncidentReplay,
    PolicyReplay,
    RegionReplay,
    StrategyReplay,
)
from simulation.cognitive.enterprise_replay import EnterpriseReplayer
from simulation.cognitive.policy_replay import PolicyReplayer
from simulation.cognitive.region_replay import RegionReplayer
from simulation.cognitive.incident_replay import IncidentReplayer
from simulation.cognitive.governance_replay import GovernanceReplayer
from simulation.cognitive.strategy_replay import StrategyReplayer

PREFIX = "SC"


class CognitiveSimulationEngine:
    """Singleton engine composing all cognitive replay engines and producing a unified simulation report."""

    _instance: CognitiveSimulationEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.enterprise_replayer = EnterpriseReplayer()
        self.policy_replayer = PolicyReplayer()
        self.region_replayer = RegionReplayer()
        self.incident_replayer = IncidentReplayer()
        self.governance_replayer = GovernanceReplayer()
        self.strategy_replayer = StrategyReplayer()

    @classmethod
    def get_instance(cls) -> CognitiveSimulationEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> CognitiveSimulationReport:
        data = data or {}
        seed = data.get("seed", 42)

        all_enterprise: list[EnterpriseReplay] = []
        all_policy: list[PolicyReplay] = []
        all_region: list[RegionReplay] = []
        all_incident: list[IncidentReplay] = []
        all_governance: list[GovernanceReplay] = []
        all_strategy: list[StrategyReplay] = []

        # 1. Enterprise Replay
        enterprise_data = data.get("enterprise_replay_data", {})
        if enterprise_data:
            e_result = self.enterprise_replayer.replay(enterprise_data, seed)
            all_enterprise.append(self.enterprise_replayer.to_schema(e_result))

        # 2. Policy Replay
        policy_data = data.get("policy_replay_data", {})
        if policy_data:
            p_result = self.policy_replayer.replay(policy_data, seed)
            all_policy.append(self.policy_replayer.to_schema(p_result))

        # 3. Region Replay
        region_data = data.get("region_replay_data", {})
        if region_data:
            r_result = self.region_replayer.replay(region_data, seed)
            all_region.append(self.region_replayer.to_schema(r_result))

        # 4. Incident Replay
        incident_data = data.get("incident_replay_data", {})
        if incident_data:
            i_result = self.incident_replayer.replay(incident_data, seed)
            all_incident.append(self.incident_replayer.to_schema(i_result))

        # 5. Governance Replay
        governance_data = data.get("governance_replay_data", {})
        if governance_data:
            g_result = self.governance_replayer.replay(governance_data, seed)
            all_governance.append(self.governance_replayer.to_schema(g_result))

        # 6. Strategy Replay
        strategy_data = data.get("strategy_replay_data", {})
        if strategy_data:
            s_result = self.strategy_replayer.replay(strategy_data, seed)
            all_strategy.append(self.strategy_replayer.to_schema(s_result))

        # Compute determinism
        all_replays = all_enterprise + all_policy + all_region + all_incident + all_governance + all_strategy
        if all_replays:
            all_deterministic = all(
                isinstance(r, EnterpriseReplay) and r.deterministic or
                isinstance(r, PolicyReplay) and r.reasoning_match or
                isinstance(r, RegionReplay) and r.score_match or
                isinstance(r, IncidentReplay) and r.priority_match or
                isinstance(r, GovernanceReplay) and r.compliance_match or
                isinstance(r, StrategyReplay) and r.recommendation_match
                for r in all_replays
            )
            overall_determinism = 100.0 if all_deterministic else 50.0
        else:
            overall_determinism = 100.0

        # Summary
        total = len(all_replays)
        summary = f"Replayed {total} cognitive artifacts; {overall_determinism:.0f}% deterministic" if total > 0 else "No data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return CognitiveSimulationReport(
            report_id=report_id,
            enterprise_replays=all_enterprise,
            policy_replays=all_policy,
            region_replays=all_region,
            incident_replays=all_incident,
            governance_replays=all_governance,
            strategy_replays=all_strategy,
            summary=summary,
            overall_determinism_pct=round(overall_determinism, 2),
        )
