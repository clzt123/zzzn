"""security/cognitive/engine — singleton cognitive security engine"""

from __future__ import annotations

import threading
import uuid
from datetime import datetime

from common.security.cognitive.schemas import (
    AIAbusePattern,
    BehavioralDriftScore,
    CognitiveIntrusionSimulation,
    CognitiveSecurityReport,
    CrossRegionSecurityFederation,
    MultiLayerAnomaly,
    PromptAttackIntelligence,
    ThreatReasoning,
)
from common.security.cognitive.threat_reasoner import AutonomousThreatReasoner
from common.security.cognitive.prompt_attack_intel import PromptAttackIntelligenceAnalyzer
from common.security.cognitive.anomaly_cognition import MultiLayerAnomalyCognition
from common.security.cognitive.abuse_detector import AIAbusePatternDetector
from common.security.cognitive.security_federation import CrossRegionSecurityFederationEngine
from common.security.cognitive.drift_scorer import BehavioralDriftScorer
from common.security.cognitive.intrusion_simulator import CognitiveIntrusionSimulatorEngine

PREFIX = "CS"


class CognitiveSecurityEngine:
    """Singleton engine composing all cognitive security analyzers into a unified report."""

    _instance: CognitiveSecurityEngine | None = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self.threat_reasoner = AutonomousThreatReasoner()
        self.prompt_attack_intel = PromptAttackIntelligenceAnalyzer()
        self.anomaly_cognition = MultiLayerAnomalyCognition()
        self.abuse_detector = AIAbusePatternDetector()
        self.security_federation = CrossRegionSecurityFederationEngine()
        self.drift_scorer = BehavioralDriftScorer()
        self.intrusion_simulator = CognitiveIntrusionSimulatorEngine()

    @classmethod
    def get_instance(cls) -> CognitiveSecurityEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict | None = None) -> CognitiveSecurityReport:
        data = data or {}

        threats: list[ThreatReasoning] = []
        threat_data = data.get("threat_data", {})
        if threat_data:
            t_result = self.threat_reasoner.reason(threat_data)
            threats.append(self.threat_reasoner.to_schema(t_result))

        prompt_attacks: list[PromptAttackIntelligence] = []
        pa_data = data.get("prompt_attack_data", {})
        if pa_data:
            pa_result = self.prompt_attack_intel.analyze(pa_data)
            for v in pa_result.get("vectors", []):
                prompt_attacks.append(PromptAttackIntelligence(
                    attack_id=f"CS-PAI-{uuid.uuid4().hex[:8]}",
                    attack_vector=v.get("attack_vector", "unknown"),
                    attack_pattern=v.get("attack_pattern", ""),
                    severity=v.get("severity", "low"),
                    detection_confidence=v.get("detection_confidence", 0.0),
                    mitigation_applied=v.get("mitigation_applied", False),
                ))

        anomalies: list[MultiLayerAnomaly] = []
        anom_data = data.get("anomaly_data", {})
        if anom_data:
            anom_result = self.anomaly_cognition.detect(anom_data)
            for a in anom_result.get("anomalies", []):
                anomalies.append(MultiLayerAnomaly(
                    anomaly_id=f"CS-MLA-{uuid.uuid4().hex[:8]}",
                    affected_layer=a.get("affected_layer", "infrastructure"),
                    anomaly_type=a.get("anomaly_type", "unknown"),
                    anomaly_score=a.get("anomaly_score", 0.0),
                    correlated_events=a.get("correlated_events", []),
                    cross_layer_propagation=a.get("cross_layer_propagation", False),
                ))

        abuse_patterns: list[AIAbusePattern] = []
        abuse_data = data.get("abuse_data", {})
        if abuse_data:
            abuse_result = self.abuse_detector.detect(abuse_data)
            for p in abuse_result.get("patterns", []):
                abuse_patterns.append(AIAbusePattern(
                    pattern_id=f"CS-AAP-{uuid.uuid4().hex[:8]}",
                    abuse_category=p.get("abuse_category", "unauthorized_access"),
                    pattern_signature=p.get("pattern_signature", ""),
                    occurrence_count=p.get("occurrence_count", 0),
                    affected_tenants=p.get("affected_tenants", []),
                    auto_blocked=p.get("auto_blocked", False),
                ))

        federations: list[CrossRegionSecurityFederation] = []
        fed_data = data.get("federation_data", {})
        if fed_data:
            fed_result = self.security_federation.federate(fed_data)
            federations.append(self.security_federation.to_schema(fed_result))

        drifts: list[BehavioralDriftScore] = []
        drift_data = data.get("drift_data", {})
        if drift_data:
            drift_result = self.drift_scorer.score(drift_data)
            drifts.append(self.drift_scorer.to_schema(drift_result))

        simulations: list[CognitiveIntrusionSimulation] = []
        sim_data = data.get("simulation_data", {})
        if sim_data:
            sim_result = self.intrusion_simulator.simulate(sim_data)
            for r in sim_result.get("results", []):
                simulations.append(CognitiveIntrusionSimulation(
                    simulation_id=f"CS-CIS-{uuid.uuid4().hex[:8]}",
                    attack_scenario=r.get("attack_scenario", ""),
                    simulated_layers=r.get("simulated_layers", []),
                    success_probability=r.get("success_probability", 0.0),
                    detected_gaps=r.get("detected_gaps", []),
                    recommended_hardening=r.get("recommended_hardening", []),
                    replay_hash=r.get("replay_hash", ""),
                ))

        # Overall security score
        scores: list[float] = [100.0]
        if threats:
            scores.append(100.0 - threats[0].severity_score)
        if drifts:
            scores.append(100.0 - drifts[0].current_deviation_pct)
        overall = sum(scores) / len(scores)

        summary_parts: list[str] = []
        if threats:
            summary_parts.append(f"Threats: {threats[0].threat_category} (severity={threats[0].severity_score:.1f})")
        if prompt_attacks:
            summary_parts.append(f"Prompt attacks: {len(prompt_attacks)} detected")
        if anomalies:
            summary_parts.append(f"Anomalies: {len(anomalies)} across layers")
        if abuse_patterns:
            summary_parts.append(f"Abuse patterns: {len(abuse_patterns)}")
        if drifts:
            summary_parts.append(f"Behavioral drift: {drifts[0].drift_severity}")
        if simulations:
            summary_parts.append(f"Intrusion sims: {len(simulations)} scenarios")

        summary = "; ".join(summary_parts) if summary_parts else "No security data available"

        report_id = f"{PREFIX}-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{uuid.uuid4().hex[:8]}"

        return CognitiveSecurityReport(
            report_id=report_id,
            threat_reasonings=threats,
            prompt_attack_intels=prompt_attacks,
            multi_layer_anomalies=anomalies,
            ai_abuse_patterns=abuse_patterns,
            security_federations=federations,
            behavioral_drifts=drifts,
            intrusion_simulations=simulations,
            overall_security_score=round(overall, 2),
            summary=summary,
        )
