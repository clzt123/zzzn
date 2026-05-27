from __future__ import annotations

import threading
from typing import Any

from .anomaly_detector import LiveAnomalyDetector
from .consistency_scorer import RealityConsistencyScorer
from .drift_converger import DriftConverger
from .factory_fingerprinter import FactoryFingerprinter
from .feedback_correlator import HumanFeedbackCorrelator
from .schemas import PREFIX, RealityTelemetryReport
from .signal_normalizer import SignalNormalizer
from .telemetry_ingestor import TelemetryIngestor


class RealityTelemetryEngine:
    _instance: RealityTelemetryEngine | None = None
    _lock: threading.Lock = threading.Lock()

    def __init__(self) -> None:
        pass

    @classmethod
    def get_instance(cls) -> "RealityTelemetryEngine":
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = cls()
        return cls._instance

    @classmethod
    def reset_instance(cls) -> None:
        with cls._lock:
            cls._instance = None

    def assess(self, data: dict[str, Any] | None = None) -> RealityTelemetryReport:
        data = data or {}

        ingestor = TelemetryIngestor()
        converger = DriftConverger()
        normalizer = SignalNormalizer()
        correlator = HumanFeedbackCorrelator()
        fingerprinter = FactoryFingerprinter()
        detector = LiveAnomalyDetector()
        scorer = RealityConsistencyScorer()

        ingestor_result = ingestor.run(data)
        converger_result = converger.run(data)
        normalizer_result = normalizer.run(data)
        correlator_result = correlator.run(data)
        fingerprinter_result = fingerprinter.run(data)
        detector_result = detector.run(data)
        scorer_result = scorer.run(data)

        ti = ingestor.to_schema(ingestor_result)
        dc = converger.to_schema(converger_result)
        sn = normalizer.to_schema(normalizer_result)
        hfc = correlator.to_schema(correlator_result)
        fbf = fingerprinter.to_schema(fingerprinter_result)
        las = detector.to_schema(detector_result)
        rcs = scorer.to_schema(scorer_result)

        overall_telemetry_score: float = (
            rcs.overall_consistency
        )

        summary: str = f"Reality Telemetry assessment: overall={overall_telemetry_score:.2f}"

        report = RealityTelemetryReport(
            telemetry_ingestion=ti,
            drift_convergence=dc,
            signal_normalization=sn,
            human_feedback_correlation=hfc,
            factory_behavior_fingerprint=fbf,
            live_anomaly_stream=las,
            reality_consistency_score=rcs,
            overall_telemetry_score=overall_telemetry_score,
            summary=summary,
        )

        return report
