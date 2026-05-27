"""ai_network/route_replay — deterministic replayable routing"""

from __future__ import annotations

import hashlib
import uuid

from ai_network.schemas import DeterministicRouteReplay


class DeterministicRouteReplayer:
    """Records and replays routing decisions for audit."""

    def __init__(self) -> None:
        self._replays: dict[str, DeterministicRouteReplay] = {}

    def record(
        self, route_id: str, input_params: dict, replay_params: dict | None = None
    ) -> DeterministicRouteReplay:
        input_hash = hashlib.sha256(str(sorted(input_params.items())).encode()).hexdigest()[:16]
        replay = DeterministicRouteReplay(
            replay_id=f"drr-{uuid.uuid4().hex[:8]}",
            route_id=route_id,
            original_input_hash=input_hash,
            replay_parameters=replay_params or input_params,
        )
        self._replays[replay.replay_id] = replay
        return replay

    def replay(self, replay_id: str, input_params: dict) -> bool:
        replay = self._replays.get(replay_id)
        if replay is None:
            return False
        current_hash = hashlib.sha256(str(sorted(input_params.items())).encode()).hexdigest()[:16]
        replay.route_consistent = current_hash == replay.original_input_hash
        return replay.route_consistent

    def verify(self, replay_id: str, input_params: dict) -> bool:
        return self.replay(replay_id, input_params)

    def list_replays(self) -> list[DeterministicRouteReplay]:
        return list(self._replays.values())
