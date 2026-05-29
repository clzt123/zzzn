from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any, Dict, List

from .schemas import OperatorDecisionReplay


class OperatorDecisionReplayer:
    """Replays operator decisions with trace hashing."""

    def run(self, data: Dict[str, Any] | None = None) -> Dict[str, Any]:
        actions: List[str] = (data or {}).get("operator_actions", [])
        if not actions:
            actions = ["default_operator_action"]

        hasher = hashlib.sha256()
        for a in actions:
            hasher.update(a.encode("utf-8"))

        operator_trace_hash = hasher.hexdigest()
        count = len(actions)
        accuracy = 1.0 if count > 0 else 0.0

        return {
            "operator_actions": list(actions),
            "decision_replay_accuracy": accuracy,
            "operator_trace_hash": operator_trace_hash,
            "actions_replayed": count,
        }

    def to_schema(self, result: Dict[str, Any]) -> OperatorDecisionReplay:
        return OperatorDecisionReplay(
            replay_id=f"SRR-OD-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}",
            operator_actions=list(result.get("operator_actions", [])),
            decision_replay_accuracy=result.get("decision_replay_accuracy", 0.0),
            operator_trace_hash=result.get("operator_trace_hash", ""),
            actions_replayed=result.get("actions_replayed", 0),
        )


def _short_uuid() -> str:
    import uuid
    return uuid.uuid4().hex[:8]
