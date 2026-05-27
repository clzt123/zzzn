from __future__ import annotations

import threading
from typing import Any, Optional

from .schemas import FactorySwarmReport
from .federated_learning import FederatedLearningCoordinator
from .pattern_propagation import CrossFactoryPatternPropagator
from .federated_rca import FederatedRCAEngine
from .anomaly_correlation import RegionalAnomalyCorrelator
from .reliability_optimizer import SwarmReliabilityOptimizer
from .knowledge_graph import SwarmKnowledgeGraphBuilder
from .topology import FactoryNeighborTopologyManager


class FactorySwarmEngine:
    _instance: Optional[FactorySwarmEngine] = None
    _lock = threading.Lock()

    def __init__(self) -> None:
        self._fl = FederatedLearningCoordinator()
        self._cp = CrossFactoryPatternPropagator()
        self._fr = FederatedRCAEngine()
        self._ra = RegionalAnomalyCorrelator()
        self._sr = SwarmReliabilityOptimizer()
        self._sk = SwarmKnowledgeGraphBuilder()
        self._fn = FactoryNeighborTopologyManager()

    @classmethod
    def get_instance(cls) -> FactorySwarmEngine:
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: Optional[dict[str, Any]] = None) -> FactorySwarmReport:
        src = data or {}

        fl_data = src.get("federated_learning", None)
        if isinstance(fl_data, dict):
            fl_result = self._fl.run(fl_data)
            fl_schema = self._fl.to_schema(fl_result)
        else:
            fl_result = self._fl.run(None)
            fl_schema = self._fl.to_schema(fl_result)

        cp_data = src.get("cross_factory_pattern", None)
        if isinstance(cp_data, dict):
            cp_result = self._cp.run(cp_data)
            cp_schema = self._cp.to_schema(cp_result)
        else:
            cp_result = self._cp.run(None)
            cp_schema = self._cp.to_schema(cp_result)

        fr_data = src.get("federated_rca", None)
        if isinstance(fr_data, dict):
            fr_result = self._fr.run(fr_data)
            fr_schema = self._fr.to_schema(fr_result)
        else:
            fr_result = self._fr.run(None)
            fr_schema = self._fr.to_schema(fr_result)

        ra_data = src.get("regional_anomaly", None)
        if isinstance(ra_data, dict):
            ra_result = self._ra.run(ra_data)
            ra_schema = self._ra.to_schema(ra_result)
        else:
            ra_result = self._ra.run(None)
            ra_schema = self._ra.to_schema(ra_result)

        sr_data = src.get("reliability_optimization", None)
        if isinstance(sr_data, dict):
            sr_result = self._sr.run(sr_data)
            sr_schema = self._sr.to_schema(sr_result)
        else:
            sr_result = self._sr.run(None)
            sr_schema = self._sr.to_schema(sr_result)

        sk_data = src.get("knowledge_graph", None)
        if isinstance(sk_data, dict):
            sk_result = self._sk.run(sk_data)
            sk_schema = self._sk.to_schema(sk_result)
        else:
            sk_result = self._sk.run(None)
            sk_schema = self._sk.to_schema(sk_result)

        fn_data = src.get("factory_topology", None)
        if isinstance(fn_data, dict):
            fn_result = self._fn.run(fn_data)
            fn_schema = self._fn.to_schema(fn_result)
        else:
            fn_result = self._fn.run(None)
            fn_schema = self._fn.to_schema(fn_result)

        # Compute overall_swarm_score as mean of all 7 component scores
        scores: list[float] = [
            fl_schema.round_accuracy,
            cp_schema.propagation_confidence,
            fr_schema.federated_confidence,
            ra_schema.correlation_strength,
            sr_schema.swarm_reliability,
            sk_schema.graph_density,
            fn_schema.topology_stability,
        ]
        overall_swarm_score = round(sum(scores) / len(scores), 4)

        # Generate summary
        parts: list[str] = [
            f"FL Accuracy: {fl_schema.round_accuracy:.4f}",
            f"Pattern Conf: {cp_schema.propagation_confidence:.4f}",
            f"RCA Conf: {fr_schema.federated_confidence:.4f}",
            f"Correlation: {ra_schema.correlation_strength:.4f}",
            f"Reliability: {sr_schema.swarm_reliability:.4f}",
            f"Graph Density: {sk_schema.graph_density:.4f}",
            f"Topology Stability: {fn_schema.topology_stability:.4f}",
            f"Overall: {overall_swarm_score:.4f}",
        ]
        summary = " | ".join(parts)

        return FactorySwarmReport(
            federated_learning=fl_schema,
            cross_factory_pattern=cp_schema,
            federated_rca=fr_schema,
            region_anomaly=ra_schema,
            reliability_optimization=sr_schema,
            knowledge_graph=sk_schema,
            factory_topology=fn_schema,
            overall_swarm_score=overall_swarm_score,
            summary=summary,
        )
