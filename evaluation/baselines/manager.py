"""evaluation/baselines/manager.py — baseline lifecycle management"""
from __future__ import annotations

from datetime import datetime, timezone

from evaluation.baselines.diff import compute_drift
from evaluation.baselines.schemas import (
    BaselineIndex,
    BaselineMetadata,
    BaselineSnapshot,
    DriftReport,
    PromoteResult,
)
from evaluation.baselines.store import SnapshotStore
from evaluation.schemas import BenchmarkReport


class BaselineManager:
    """Manages the full lifecycle of baseline snapshots.

    Usage:
        store = SnapshotStore()
        mgr = BaselineManager(store)

        # Create a new snapshot
        meta = mgr.snapshot(report, version="1.0.0", description="Initial baseline")

        # Promote to active
        result = mgr.promote(meta.snapshot_id)

        # Compare two snapshots
        drift = mgr.compare("v1.0.0-snap1", "v1.0.0-snap2")
    """

    def __init__(self, store: SnapshotStore | None = None):
        self.store = store or SnapshotStore()

    def snapshot(
        self,
        report: BenchmarkReport,
        *,
        version: str,
        description: str = "",
        git_commit: str = "",
        git_branch: str = "",
        predecessor: str | None = None,
    ) -> BaselineMetadata:
        """Create an immutable baseline snapshot from a benchmark report.

        Args:
            report: The benchmark report to snapshot.
            version: Semver version for this snapshot.
            description: Human-readable description.
            git_commit: Git commit SHA at time of benchmark.
            git_branch: Git branch at time of benchmark.
            predecessor: Previous snapshot_id in the evolution chain.

        Returns:
            BaselineMetadata for the new snapshot.
        """
        if predecessor is None:
            index = self.store.load_index()
            if index.snapshots:
                predecessor = index.snapshots[-1].snapshot_id

        snapshot_id = self._generate_snapshot_id(version)

        metadata = BaselineMetadata(
            snapshot_id=snapshot_id,
            version=version,
            created_at=datetime.now(timezone.utc),
            git_commit=git_commit,
            git_branch=git_branch,
            description=description,
            report_reference=report.report_id,
            predecessor=predecessor,
        )

        regression_vs_previous = None
        if report.regression and report.regression.regressions_detected:
            regression_vs_previous = {
                "detected": report.regression.regressions_detected,
                "degraded_metrics": report.regression.degraded_metrics,
                "summary": report.regression.summary,
            }

        snapshot = BaselineSnapshot(
            metadata=metadata,
            pass_rate=report.pass_rate,
            aggregate_hallucination_score=report.aggregate_hallucination_score,
            aggregate_citation_score=report.aggregate_citation_score,
            calibration_ece=report.aggregate_calibration.ece,
            calibration_mce=report.aggregate_calibration.mce,
            regression_vs_previous=regression_vs_previous,
            case_details={
                "total_cases": report.total_cases,
                "passed_cases": report.passed_cases,
                "failed_cases": report.failed_cases,
            },
        )

        return self.store.save(snapshot)

    def promote(
        self, snapshot_id: str, *, force: bool = False
    ) -> PromoteResult:
        """Promote a snapshot to the active baseline.

        Args:
            snapshot_id: The snapshot to promote.
            force: If True, bypass gate checks.

        Returns:
            PromoteResult with promotion details.
        """
        snapshot = self.store.load(snapshot_id)
        if snapshot is None:
            return PromoteResult(
                snapshot_id=snapshot_id,
                gates_passed=False,
                approval_required=True,
                message=f"Snapshot {snapshot_id} not found",
            )

        current_active = self.store.load_active()
        previous_active_id = current_active.metadata.snapshot_id if current_active else None

        if previous_active_id == snapshot_id:
            return PromoteResult(
                snapshot_id=snapshot_id,
                previous_active_id=previous_active_id,
                gates_passed=True,
                approval_required=False,
                message=f"Snapshot {snapshot_id} is already the active baseline",
            )

        gates_passed = force or previous_active_id is None
        if not force and previous_active_id is not None:
            drift = self.compare(previous_active_id, snapshot_id)
            has_regression = any(
                t == "degrading" for t in drift.trends.values()
            )
            gates_passed = not has_regression

        if not gates_passed and not force:
            return PromoteResult(
                snapshot_id=snapshot_id,
                previous_active_id=previous_active_id,
                gates_passed=False,
                approval_required=True,
                message="Promotion blocked: regression detected. Use force=True to override.",
            )

        self.store.set_active(snapshot)
        return PromoteResult(
            snapshot_id=snapshot_id,
            previous_active_id=previous_active_id,
            gates_passed=True,
            approval_required=not force,
            message=f"Snapshot {snapshot_id} promoted to active baseline",
        )

    def rollback(self, target_snapshot_id: str) -> PromoteResult:
        """Rollback to a previous snapshot as the active baseline.

        Args:
            target_snapshot_id: The snapshot to rollback to.

        Returns:
            PromoteResult with rollback details.
        """
        snapshot = self.store.load(target_snapshot_id)
        if snapshot is None:
            return PromoteResult(
                snapshot_id=target_snapshot_id,
                gates_passed=False,
                approval_required=True,
                message=f"Snapshot {target_snapshot_id} not found",
            )

        current_active = self.store.load_active()
        previous_active_id = current_active.metadata.snapshot_id if current_active else None

        self.store.set_active(snapshot)
        return PromoteResult(
            snapshot_id=target_snapshot_id,
            previous_active_id=previous_active_id,
            gates_passed=False,
            approval_required=False,
            message=f"Rolled back from {previous_active_id} to {target_snapshot_id}",
        )

    def compare(self, snapshot_id_a: str, snapshot_id_b: str) -> DriftReport:
        """Compare two snapshots and produce a drift report.

        Args:
            snapshot_id_a: Older snapshot (baseline).
            snapshot_id_b: Newer snapshot (comparison).

        Returns:
            DriftReport with per-metric deltas and trends.
        """
        snap_a = self.store.load(snapshot_id_a)
        snap_b = self.store.load(snapshot_id_b)

        if snap_a is None or snap_b is None:
            missing = snapshot_id_a if snap_a is None else snapshot_id_b
            return DriftReport(
                baseline_range=(snapshot_id_a, snapshot_id_b),
                span_count=0,
                summary=f"Snapshot {missing} not found",
            )

        return compute_drift([snap_a, snap_b])

    def list_snapshots(
        self, limit: int = 50
    ) -> list[BaselineMetadata]:
        """List stored snapshots, newest first."""
        snapshots = self.store.list_snapshots()
        return snapshots[:limit]

    def load_index(self) -> BaselineIndex:
        """Load the snapshot index."""
        return self.store.load_index()

    def load_active(self) -> BaselineSnapshot | None:
        """Load the currently active baseline."""
        return self.store.load_active()

    def drift_analysis(
        self, lookback: int = 5
    ) -> DriftReport:
        """Analyze drift across the last N snapshots.

        Args:
            lookback: Number of recent snapshots to include.

        Returns:
            DriftReport with trends, slopes, and acceleration points.
        """
        snapshots_meta = self.store.list_snapshots()
        recent = snapshots_meta[:lookback]

        if len(recent) < 2:
            return DriftReport(
                span_count=len(recent),
                summary=f"Insufficient snapshots for drift analysis (need >=2, have {len(recent)})",
            )

        loaded: list[BaselineSnapshot] = []
        for meta in reversed(recent):  # oldest first
            snap = self.store.load(meta.snapshot_id)
            if snap:
                loaded.append(snap)

        if len(loaded) < 2:
            return DriftReport(
                span_count=len(loaded),
                summary="Insufficient loaded snapshots for drift analysis",
            )

        return compute_drift(loaded)

    def _generate_snapshot_id(self, version: str) -> str:
        """Generate a snapshot ID: v{version}-{date}-{short_hash}."""
        import hashlib
        import uuid

        date_str = datetime.now(timezone.utc).strftime("%Y%m%d")
        short_hash = hashlib.sha256(str(uuid.uuid4()).encode()).hexdigest()[:8]
        return f"v{version}-{date_str}-{short_hash}"
