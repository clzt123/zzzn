"""CMF autonomous_adaptation — Adaptation engine with signature generation."""
from __future__ import annotations

import hashlib
import time
import uuid
from typing import Any

from cognition.meta_fabric.schemas import AutonomousCognitionAdaptation


class AutonomousCognitionAdapter:
    """Handles autonomous adaptation events with state transition tracking and signatures."""

    def adapt(self, data: dict[str, Any]) -> dict[str, Any]:
        """Execute an adaptation based on input stimulus.

        Args:
            data: Dict with optional keys: adaptation_id, stimulus, pre_adaptation_state.

        Returns:
            Dict with adaptation result including success flag and adaptation signature.
        """
        adaptation_id: str = data.get("adaptation_id", str(uuid.uuid4()))
        stimulus: str = data.get("stimulus", "")
        pre_adaptation_state: str = data.get("pre_adaptation_state", "")

        # Simulate adaptation time
        start = time.perf_counter()
        adaptation_success = bool(stimulus)  # succeeds if stimulus is non-empty
        post_adaptation_state = (
            f"adapted({pre_adaptation_state})" if adaptation_success else pre_adaptation_state
        )
        elapsed_ms = (time.perf_counter() - start) * 1000.0
        adaptation_speed_ms = round(elapsed_ms, 4)

        # Generate adaptation signature
        sig_content = f"{adaptation_id}:{stimulus}:{post_adaptation_state}"
        adaptation_signature = hashlib.sha256(sig_content.encode("utf-8")).hexdigest()[:16]

        return {
            "adaptation_id": adaptation_id,
            "stimulus": stimulus,
            "pre_adaptation_state": pre_adaptation_state,
            "post_adaptation_state": post_adaptation_state,
            "adaptation_speed_ms": adaptation_speed_ms,
            "adaptation_success": adaptation_success,
            "adaptation_signature": adaptation_signature,
        }

    def to_schema(self, result: dict[str, Any]) -> AutonomousCognitionAdaptation:
        """Convert an adapt result dict to an AutonomousCognitionAdaptation schema object."""
        return AutonomousCognitionAdaptation(**result)
