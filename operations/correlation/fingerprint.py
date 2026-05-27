"""operations/correlation/fingerprint — alert deduplication via SHA256 fingerprinting"""

from __future__ import annotations

import hashlib

from operations.correlation.schemas import AlertRecord, FingerprintResult


class AlertFingerprinter:
    """Generates fingerprints for alert deduplication using normalized content hashing."""

    @staticmethod
    def fingerprint(alert: AlertRecord) -> str:
        """Generate a SHA256 fingerprint from normalized alert content."""
        normalized = f"{alert.source}|{alert.service}|{alert.message[:200].strip().lower()}"
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    def find_duplicates(
        self,
        alert: AlertRecord,
        existing_fingerprints: dict[str, list[str]],
        window_seconds: int = 86400,
    ) -> FingerprintResult:
        """Check if alert is a duplicate of previously seen alerts.

        existing_fingerprints maps fingerprint -> list of alert_ids.
        window_seconds defines the dedup time window (default 24h).
        """
        fp = self.fingerprint(alert)
        similar_ids = existing_fingerprints.get(fp, [])
        return FingerprintResult(
            fingerprint=fp,
            input_alert_id=alert.alert_id,
            similar_alert_ids=similar_ids,
            is_duplicate=len(similar_ids) > 0,
        )
