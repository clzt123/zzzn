"""simulation/grid/engine — singleton simulation grid engine composing all seven replayers"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from simulation.grid.schemas import (
    CrossDomainReplay,
    EnterpriseScaleReplay,
    GovernanceReplay,
    InfrastructureReplay,
    NeuralGraphReplay,
    RegionalReplay,
    SimulationGridReport,
    SovereigntyReplay,
)
from simulation.grid.enterprise_replay import EnterpriseScaleReplayer
from simulation.grid.infrastructure_replay import InfrastructureReplayer
from simulation.grid.governance_replay import GovernanceReplayer
from simulation.grid.sovereignty_replay import SovereigntyReplayer
from simulation.grid.regional_replay import RegionalReplayer
from simulation.grid.cross_domain_replay import CrossDomainReplayer
from simulation.grid.neural_graph_replay import NeuralGraphReplayer

PREFIX = "SIMG"


class SimulationGridEngine:
    """Singleton engine composing all seven grid replay engines and producing a unified simulation grid report."""

    _instance: SimulationGridEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.enterprise_replayer = EnterpriseScaleReplayer()
        self.infrastructure_replayer = InfrastructureReplayer()
        self.governance_replayer = GovernanceReplayer()
        self.sovereignty_replayer = SovereigntyReplayer()
        self.regional_replayer = RegionalReplayer()
        self.cross_domain_replayer = CrossDomainReplayer()
        self.neural_graph_replayer = NeuralGraphReplayer()

    @classmethod
    def get_instance(cls) -> SimulationGridEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> SimulationGridReport:
        data = data or {}
        seed = data.get("seed", 42)

        all_enterprise: list[EnterpriseScaleReplay] = []
        all_infrastructure: list[InfrastructureReplay] = []
        all_governance: list[GovernanceReplay] = []
        all_sovereignty: list[SovereigntyReplay] = []
        all_regional: list[RegionalReplay] = []
        all_cross_domain: list[CrossDomainReplay] = []
        all_neural_graph: list[NeuralGraphReplay] = []

        # 1. Enterprise Replay
        enterprise_data = data.get("enterprise_data", {})
        if enterprise_data:
            e_result = self.enterprise_replayer.replay(enterprise_data, seed)
            all_enterprise.append(self.enterprise_replayer.to_schema(e_result))

        # 2. Infrastructure Replay
        infrastructure_data = data.get("infrastructure_data", {})
        if infrastructure_data:
            i_result = self.infrastructure_replayer.replay(infrastructure_data, seed)
            all_infrastructure.append(self.infrastructure_replayer.to_schema(i_result))

        # 3. Governance Replay
        governance_data = data.get("governance_data", {})
        if governance_data:
            g_result = self.governance_replayer.replay(governance_data, seed)
            all_governance.append(self.governance_replayer.to_schema(g_result))

        # 4. Sovereignty Replay
        sovereignty_data = data.get("sovereignty_data", {})
        if sovereignty_data:
            sov_result = self.sovereignty_replayer.replay(sovereignty_data, seed)
            all_sovereignty.append(self.sovereignty_replayer.to_schema(sov_result))

        # 5. Regional Replay
        regional_data = data.get("regional_data", {})
        if regional_data:
            reg_result = self.regional_replayer.replay(regional_data, seed)
            all_regional.append(self.regional_replayer.to_schema(reg_result))

        # 6. Cross-Domain Replay
        cross_domain_data = data.get("cross_domain_data", {})
        if cross_domain_data:
            cd_result = self.cross_domain_replayer.replay(cross_domain_data, seed)
            all_cross_domain.append(self.cross_domain_replayer.to_schema(cd_result))

        # 7. Neural Graph Replay
        neural_graph_data = data.get("neural_graph_data", {})
        if neural_graph_data:
            ng_result = self.neural_graph_replayer.replay(neural_graph_data, seed)
            all_neural_graph.append(self.neural_graph_replayer.to_schema(ng_result))

        # Compute overall score
        all_replays = (
            all_enterprise
            + all_infrastructure
            + all_governance
            + all_sovereignty
            + all_regional
            + all_cross_domain
            + all_neural_graph
        )
        total_replays = len(all_replays)

        if total_replays > 0:
            all_valid = all(
                isinstance(r, EnterpriseScaleReplay)
                and r.deterministic
                and r.outputs_match
                or isinstance(r, InfrastructureReplay)
                and r.rollback_safe
                or isinstance(r, GovernanceReplay)
                and r.audit_match
                or isinstance(r, SovereigntyReplay)
                and r.compliance_match
                or isinstance(r, RegionalReplay)
                and r.score_match
                or isinstance(r, CrossDomainReplay)
                and r.domain_match
                or isinstance(r, NeuralGraphReplay)
                and r.graph_match
                for r in all_replays
            )
            overall_score = 100.0 if all_valid else 50.0
        else:
            overall_score = 100.0

        # Summary
        if total_replays > 0:
            summary = f"Simulation grid replayed {total_replays} artifacts across 7 domains; overall score {overall_score:.0f}%"
        else:
            summary = "No simulation grid data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return SimulationGridReport(
            report_id=report_id,
            enterprise_data=all_enterprise,
            infrastructure_data=all_infrastructure,
            governance_data=all_governance,
            sovereignty_data=all_sovereignty,
            regional_data=all_regional,
            cross_domain_data=all_cross_domain,
            neural_graph_data=all_neural_graph,
            summary=summary,
            overall_score=round(overall_score, 2),
            total_replays=total_replays,
        )
