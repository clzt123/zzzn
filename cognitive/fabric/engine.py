"""cognitive/fabric/engine — singleton cross-domain fabric engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from cognitive.fabric.schemas import (
    CrossDomainFabricReport,
    FinancialIntelligence,
    GovernanceIntelligence,
    MESIntelligence,
    OperationalIntelligence,
    RCAIntelligence,
    ReliabilityIntelligence,
    SupplyChainIntelligence,
)
from cognitive.fabric.mes_fabric import MESIntelligenceFabric
from cognitive.fabric.rca_fabric import RCAIntelligenceFabric
from cognitive.fabric.ops_fabric import OperationalIntelligenceFabric
from cognitive.fabric.governance_fabric import GovernanceIntelligenceFabric
from cognitive.fabric.reliability_fabric import ReliabilityIntelligenceFabric
from cognitive.fabric.financial_fabric import FinancialIntelligenceFabric
from cognitive.fabric.supply_chain_fabric import SupplyChainIntelligenceFabric

PREFIX = "CF"


class CrossDomainFabricEngine:
    """Singleton engine composing all domain intelligence fabrics and producing a unified report."""

    _instance: CrossDomainFabricEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.mes_fabric = MESIntelligenceFabric()
        self.rca_fabric = RCAIntelligenceFabric()
        self.ops_fabric = OperationalIntelligenceFabric()
        self.governance_fabric = GovernanceIntelligenceFabric()
        self.reliability_fabric = ReliabilityIntelligenceFabric()
        self.financial_fabric = FinancialIntelligenceFabric()
        self.supply_chain_fabric = SupplyChainIntelligenceFabric()

    @classmethod
    def get_instance(cls) -> CrossDomainFabricEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> CrossDomainFabricReport:
        data = data or {}

        mes_result = self.mes_fabric.analyze(data.get("mes_data", {}))
        mes = self.mes_fabric.to_schema(mes_result)

        rca_result = self.rca_fabric.analyze(data.get("rca_data", {}))
        rca = self.rca_fabric.to_schema(rca_result)

        ops_result = self.ops_fabric.analyze(data.get("ops_data", {}))
        ops = self.ops_fabric.to_schema(ops_result)

        gov_result = self.governance_fabric.analyze(data.get("governance_data", {}))
        gov = self.governance_fabric.to_schema(gov_result)

        rel_result = self.reliability_fabric.analyze(data.get("reliability_data", {}))
        rel = self.reliability_fabric.to_schema(rel_result)

        fin_result = self.financial_fabric.analyze(data.get("financial_data", {}))
        fin = self.financial_fabric.to_schema(fin_result)

        sc_result = self.supply_chain_fabric.analyze(data.get("supply_chain_data", {}))
        sc = self.supply_chain_fabric.to_schema(sc_result)

        # Cross-domain correlations
        correlations = self._compute_correlations(
            mes=mes, rca=rca, ops=ops, gov=gov, rel=rel, fin=fin, sc=sc
        )

        # Overall fabric health
        health_scores = [
            100 - mes.shutdown_risk_pct,
            max(0, 100 - rca.mean_time_to_detect_min),
            ops.change_success_rate,
            gov.compliance_pct,
            rel.overall_sla_pct,
            100 - fin.waste_pct,
            100 - sc.disruption_probability_pct,
        ]
        overall_health = sum(health_scores) / len(health_scores) if health_scores else 50.0

        # Summary
        summary_parts = [
            f"MES: OEE {mes.oee_pct:.1f}%, Shutdown Risk {mes.shutdown_risk_pct:.1f}%",
            f"RCA: {rca.active_investigations} active investigations",
            f"Ops: {ops.healthy_services}/{ops.total_services} services healthy",
            f"Governance: {gov.compliance_pct:.1f}% compliant",
            f"Reliability: SLA {rel.overall_sla_pct:.1f}%",
            f"Financial: {fin.budget_utilization_pct:.1f}% budget utilized",
            f"Supply Chain: Disruption {sc.disruption_probability_pct:.1f}%",
        ]
        summary = "; ".join(summary_parts)

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return CrossDomainFabricReport(
            report_id=report_id,
            mes_intelligence=[mes],
            rca_intelligence=[rca],
            operational_intelligence=[ops],
            governance_intelligence=[gov],
            reliability_intelligence=[rel],
            financial_intelligence=[fin],
            supply_chain_intelligence=[sc],
            cross_domain_correlations=correlations,
            summary=summary,
            overall_fabric_health=round(overall_health, 2),
        )

    def _compute_correlations(
        self,
        mes: MESIntelligence,
        rca: RCAIntelligence,
        ops: OperationalIntelligence,
        gov: GovernanceIntelligence,
        rel: ReliabilityIntelligence,
        fin: FinancialIntelligence,
        sc: SupplyChainIntelligence,
    ) -> list[dict]:
        correlations: list[dict] = []

        # MES <-> Supply Chain
        if mes.shutdown_risk_pct > 30 and sc.disruption_probability_pct > 30:
            correlations.append({
                "domains": ["mes", "supply_chain"],
                "type": "risk_alignment",
                "strength": round((mes.shutdown_risk_pct + sc.disruption_probability_pct) / 2, 2),
                "insight": "MES shutdown risk aligns with supply chain disruption probability",
            })

        # Reliability <-> Ops
        if rel.slo_violations_this_month > 0 and ops.degraded_services > 0:
            correlations.append({
                "domains": ["reliability", "operations"],
                "type": "causal",
                "strength": round(rel.slo_violations_this_month / max(ops.degraded_services, 1) * 50, 2),
                "insight": "SLO violations correlate with degraded services",
            })

        # Financial <-> Governance
        if fin.waste_pct > 10 and gov.compliance_pct < 90:
            correlations.append({
                "domains": ["financial", "governance"],
                "type": "efficiency_gap",
                "strength": round((fin.waste_pct + (100 - gov.compliance_pct)) / 2, 2),
                "insight": "Financial waste correlates with governance compliance gaps",
            })

        return correlations
