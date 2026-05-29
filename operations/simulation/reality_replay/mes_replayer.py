from __future__ import annotations

import hashlib
from datetime import datetime
from typing import Any, Dict, List

from .schemas import MESDeterministicReplay


class MESDeterministicReplayer:
    """Deterministic MES event replay with chain hashing."""

    def run(self, data: Dict[str, Any] | None = None) -> Dict[str, Any]:
        events: List[str] = (data or {}).get("mes_events", [])
        if not events:
            events = ["default_mes_event"]

        hasher = hashlib.sha256()
        for e in events:
            hasher.update(e.encode("utf-8"))

        mes_hash_chain = hasher.hexdigest()
        steps = len(events)
        integrity = 1.0 if steps > 0 else 0.0

        return {
            "mes_events": list(events),
            "replay_integrity": integrity,
            "mes_hash_chain": mes_hash_chain,
            "deterministic_steps": steps,
        }

    def to_schema(self, result: Dict[str, Any]) -> MESDeterministicReplay:
        return MESDeterministicReplay(
            replay_id=f"SRR-MD-{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}-{_short_uuid()}",
            mes_events=list(result.get("mes_events", [])),
            replay_integrity=result.get("replay_integrity", 0.0),
            mes_hash_chain=result.get("mes_hash_chain", ""),
            deterministic_steps=result.get("deterministic_steps", 0),
        )


def _short_uuid() -> str:
    import uuid
    return uuid.uuid4().hex[:8]
