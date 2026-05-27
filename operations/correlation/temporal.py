"""operations/correlation/temporal — temporal correlation via time-window co-occurrence"""

from __future__ import annotations

from operations.correlation.schemas import AlertRecord, TemporalCorrelation


class TemporalCorrelator:
    """Finds alerts that co-occur within a configurable time window."""

    def correlate(
        self, alerts: list[AlertRecord], window_minutes: int = 15
    ) -> list[TemporalCorrelation]:
        """Find groups of alerts where timestamps fall within the same time window.

        Uses sorted timestamps with a two-pointer sweep.
        """
        if len(alerts) < 2:
            return []

        # Sort by timestamp
        sorted_alerts = sorted(alerts, key=lambda a: a.timestamp)

        correlations: list[TemporalCorrelation] = []
        window_seconds = window_minutes * 60

        i = 0
        while i < len(sorted_alerts):
            j = i + 1
            co_occurring = [sorted_alerts[i].alert_id]

            while j < len(sorted_alerts):
                delta = (sorted_alerts[j].timestamp - sorted_alerts[i].timestamp).total_seconds()
                if delta <= window_seconds:
                    co_occurring.append(sorted_alerts[j].alert_id)
                    j += 1
                else:
                    break

            if len(co_occurring) >= 2:
                significance = min(1.0, (len(co_occurring) - 1) / 10.0)
                correlations.append(TemporalCorrelation(
                    alert_ids=co_occurring,
                    window_start=sorted_alerts[i].timestamp,
                    window_end=sorted_alerts[j - 1].timestamp if j > i + 1 else sorted_alerts[i].timestamp,
                    co_occurrence_count=len(co_occurring),
                    significance=round(significance, 4),
                ))
                i = j  # Skip past the co-occurring group
            else:
                i += 1

        return correlations
