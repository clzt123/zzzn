"""operations/incident_command/timeline — immutable incident timeline"""

from __future__ import annotations

import uuid
from datetime import datetime

from operations.incident_command.schemas import IncidentTimelineEntry


class TimelineStore:
    """Stores immutable incident timeline entries."""

    def __init__(self) -> None:
        self._entries: dict[str, list[IncidentTimelineEntry]] = {}

    def add(
        self,
        incident_id: str,
        event_type: str,
        description: str = "",
        actor: str = "system",
    ) -> IncidentTimelineEntry:
        entry = IncidentTimelineEntry(
            entry_id=f"tle-{uuid.uuid4().hex[:8]}",
            incident_id=incident_id,
            event_type=event_type,
            description=description,
            actor=actor,
        )
        if incident_id not in self._entries:
            self._entries[incident_id] = []
        self._entries[incident_id].append(entry)
        return entry

    def get_entries(self, incident_id: str) -> list[IncidentTimelineEntry]:
        return self._entries.get(incident_id, [])

    def get_last_entry(self, incident_id: str) -> IncidentTimelineEntry | None:
        entries = self.get_entries(incident_id)
        return entries[-1] if entries else None

    def entry_count(self, incident_id: str) -> int:
        return len(self.get_entries(incident_id))
