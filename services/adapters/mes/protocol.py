"""adapters/mes/protocol.py â?MES Adapter Protocol (v1.0.0)

The contract that every MES adapter must fulfill.
Uses typing.Protocol for structural subtyping â?no inheritance required,
but adapters SHOULD extend BaseMESAdapter for timeout/retry/circuit behavior.
"""
from typing import Protocol, runtime_checkable
from services.adapters.mes.models import (
    WorkOrder,
    DefectRecord,
    InspectionRecord,
    MaterialLot,
    EquipmentStatus,
    TraceRecord,
)


@runtime_checkable
class MESAdapter(Protocol):
    """Protocol defining the MES integration contract.

    Every MES adapter (Foxconn, DISPATCH, mock) implements this contract.
    The system routes to the correct adapter via MESAdapterRegistry, never
    via `if mes_type == ...` branching.
    """

    @property
    def adapter_name(self) -> str:
        """Unique adapter identifier, e.g. 'foxconn', 'dispatch'."""
        ...

    @property
    def factory_id(self) -> str:
        """The factory this adapter instance is bound to."""
        ...

    # ── Query Methods ──────────────────────────────────────────

    async def get_work_order(self, work_order_id: str) -> WorkOrder:
        """Fetch a single work order by ID."""
        ...

    async def list_work_orders(self, production_line: str, limit: int = 100) -> list[WorkOrder]:
        """List active work orders for a production line."""
        ...

    async def get_defect(self, defect_id: str) -> DefectRecord:
        """Fetch a single defect record by ID."""
        ...

    async def list_defects(
        self, work_order_id: str = "", station: str = "", limit: int = 100
    ) -> list[DefectRecord]:
        """List defect records, optionally filtered by work order or station."""
        ...

    async def get_inspection(self, inspection_id: str) -> InspectionRecord:
        """Fetch a single inspection record by ID."""
        ...

    async def list_inspections(
        self, work_order_id: str = "", inspection_type: str = "", limit: int = 100
    ) -> list[InspectionRecord]:
        """List inspection records, optionally filtered."""
        ...

    async def get_material_lot(self, lot_number: str) -> MaterialLot:
        """Fetch material lot information by lot number."""
        ...

    async def get_equipment_status(self, equipment_id: str) -> EquipmentStatus:
        """Fetch current equipment status."""
        ...

    async def list_equipment(self, production_line: str = "") -> list[EquipmentStatus]:
        """List equipment status, optionally filtered by line."""
        ...

    async def trace_material(self, lot_number: str) -> list[TraceRecord]:
        """Trace a material lot through the production process."""
        ...

    # ── Health / Metadata ──────────────────────────────────────

    async def health_check(self) -> bool:
        """Check if the MES API is reachable and authenticated."""
        ...

    async def get_schema_version(self) -> str:
        """Return the MES API schema version this adapter targets."""
        ...
