"""adapters/mes/mock/adapter.py â?Mock MES adapter for development (v1.0.0)

Returns realistic but hardcoded data. Used when no real MES is available.
"""
from datetime import datetime, timedelta, timezone

from services.adapters.mes.base import BaseMESAdapter
from services.adapters.mes.models import (
    WorkOrder,
    DefectRecord,
    InspectionRecord,
    MaterialLot,
    EquipmentStatus,
    TraceRecord,
    DefectCategory,
    InspectionType,
    EquipmentState,
    LotStatus,
)


class MockMESAdapter(BaseMESAdapter):
    """Mock MES adapter â?returns sample data for development/testing."""

    def __init__(self, factory_id: str = "mock"):
        super().__init__(
            adapter_name="mock",
            factory_id=factory_id,
            timeout_seconds=5.0,
            max_retries=0,
            circuit_breaker_threshold=999,
        )

    async def health_check(self) -> bool:
        return True

    async def get_schema_version(self) -> str:
        return "1.0.0"

    # ── Query Methods ──────────────────────────────────────────

    async def get_work_order(self, work_order_id: str) -> WorkOrder:
        return WorkOrder(
            work_order_id=work_order_id,
            product_code="PROD-001",
            production_line="SMT-L3",
            quantity_planned=10000,
            quantity_produced=8750,
            status="in_progress",
            start_time=datetime.now(timezone.utc) - timedelta(hours=8),
            factory_id=self._factory_id,
        )

    async def list_work_orders(
        self, production_line: str = "", limit: int = 100
    ) -> list[WorkOrder]:
        return [self.get_work_order(f"WO-{i:04d}") for i in range(min(limit, 10))]

    async def get_defect(self, defect_id: str) -> DefectRecord:
        return DefectRecord(
            defect_id=defect_id,
            defect_code="D-032",
            category=DefectCategory.BRIDGING,
            station="SMT-AOI-03",
            production_line="SMT-L3",
            work_order_id="WO-0001",
            material_batch="LOT-2024-001",
            equipment_id="EQ-SMT-07",
            symptom="Solder bridging on QFP pins",
            severity="major",
            detected_at=datetime.now(timezone.utc) - timedelta(hours=2),
            factory_id=self._factory_id,
        )

    async def list_defects(
        self, work_order_id: str = "", station: str = "", limit: int = 100
    ) -> list[DefectRecord]:
        return [self.get_defect(f"DEF-{i:04d}") for i in range(min(limit, 5))]

    async def get_inspection(self, inspection_id: str) -> InspectionRecord:
        return InspectionRecord(
            inspection_id=inspection_id,
            inspection_type=InspectionType.AOI,
            work_order_id="WO-0001",
            station="SMT-AOI-03",
            total_units=1000,
            pass_units=987,
            fail_units=13,
            yield_rate=98.7,
            defects_found=["DEF-0001", "DEF-0002"],
            inspected_at=datetime.now(timezone.utc) - timedelta(hours=1),
            factory_id=self._factory_id,
        )

    async def list_inspections(
        self, work_order_id: str = "", inspection_type: str = "", limit: int = 100
    ) -> list[InspectionRecord]:
        return [
            self.get_inspection(f"INSP-{i:04d}") for i in range(min(limit, 5))
        ]

    async def get_material_lot(self, lot_number: str) -> MaterialLot:
        return MaterialLot(
            lot_number=lot_number,
            material_code="MAT-0402-100nF",
            supplier_code="SUPP-001",
            quantity_received=50000,
            quantity_remaining=32000,
            status=LotStatus.IN_USE,
            received_date=datetime.now(timezone.utc) - timedelta(days=30),
            factory_id=self._factory_id,
        )

    async def get_equipment_status(self, equipment_id: str) -> EquipmentStatus:
        return EquipmentStatus(
            equipment_id=equipment_id,
            equipment_type="SMT-Pick-and-Place",
            production_line="SMT-L3",
            state=EquipmentState.RUNNING,
            current_program="PROD-001-v2",
            last_maintenance=datetime.now(timezone.utc) - timedelta(days=7),
            uptime_hours=168.0,
            factory_id=self._factory_id,
        )

    async def list_equipment(
        self, production_line: str = ""
    ) -> list[EquipmentStatus]:
        return [
            self.get_equipment_status("EQ-SMT-07"),
            self.get_equipment_status("EQ-AOI-02"),
            self.get_equipment_status("EQ-ICT-04"),
        ]

    async def trace_material(self, lot_number: str) -> list[TraceRecord]:
        return [
            TraceRecord(
                trace_id=f"TR-{lot_number}-1",
                work_order_id="WO-0001",
                material_batch=lot_number,
                component_lots=["LOT-001", "LOT-002"],
                stations_passed=["SMT-SPI", "SMT-PNP", "SMT-AOI"],
                operators=["OP-001", "OP-002"],
                start_time=datetime.now(timezone.utc) - timedelta(hours=12),
                end_time=datetime.now(timezone.utc) - timedelta(hours=10),
                factory_id=self._factory_id,
            )
        ]
