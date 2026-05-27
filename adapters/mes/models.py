"""adapters/mes/models.py — Industrial semantic DTOs (v1.0.0)

These are the unified data models that ALL MES adapters must return.
They represent the industrial domain independently of any specific MES vendor.

Mapping rule:
  MES Raw JSON → Adapter-specific parser → These DTOs → Domain Entities
                                                         (domain/quality/entities.py)
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum


# ── Unified Industrial Enums ───────────────────────────────────────


class DefectCategory(StrEnum):
    BRIDGING = "bridging"
    OPEN_CIRCUIT = "open_circuit"
    SHORT = "short"
    MISALIGNMENT = "misalignment"
    TOMBSTONE = "tombstone"
    VOID = "void"
    INSUFFICIENT = "insufficient"
    EXCESS = "excess"
    COLD_JOINT = "cold_joint"
    COMPONENT_MISSING = "component_missing"
    POLARITY_REVERSED = "polarity_reversed"
    UNKNOWN = "unknown"


class InspectionType(StrEnum):
    AOI = "aoi"
    SPI = "spi"
    ICT = "ict"
    FCT = "fct"
    VISUAL = "visual"
    XRAY = "xray"


class EquipmentState(StrEnum):
    RUNNING = "running"
    IDLE = "idle"
    MAINTENANCE = "maintenance"
    FAULT = "fault"
    OFFLINE = "offline"


class LotStatus(StrEnum):
    RECEIVED = "received"
    IN_USE = "in_use"
    EXHAUSTED = "exhausted"
    QUARANTINED = "quarantined"
    RELEASED = "released"


# ── Industrial DTOs ────────────────────────────────────────────────


@dataclass
class WorkOrder:
    """Production work order from MES."""
    work_order_id: str
    product_code: str
    production_line: str
    quantity_planned: int
    quantity_produced: int = 0
    status: str = "open"
    start_time: datetime | None = None
    end_time: datetime | None = None
    factory_id: str = ""
    raw_data: dict = field(default_factory=dict)  # original MES payload for audit


@dataclass
class DefectRecord:
    """Defect record from MES inspection station."""
    defect_id: str
    defect_code: str
    category: DefectCategory = DefectCategory.UNKNOWN
    station: str = ""
    production_line: str = ""
    work_order_id: str = ""
    material_batch: str = ""
    equipment_id: str = ""
    symptom: str = ""
    severity: str = "minor"
    detected_at: datetime | None = None
    image_urls: list[str] = field(default_factory=list)
    factory_id: str = ""
    raw_data: dict = field(default_factory=dict)


@dataclass
class InspectionRecord:
    """Inspection result from AOI/SPI/ICT/FCT station."""
    inspection_id: str
    inspection_type: InspectionType
    work_order_id: str = ""
    station: str = ""
    total_units: int = 0
    pass_units: int = 0
    fail_units: int = 0
    yield_rate: float = 0.0
    defects_found: list[str] = field(default_factory=list)
    inspected_at: datetime | None = None
    factory_id: str = ""
    raw_data: dict = field(default_factory=dict)


@dataclass
class MaterialLot:
    """Material / component lot from MES or WMS."""
    lot_number: str
    material_code: str
    supplier_code: str = ""
    quantity_received: int = 0
    quantity_remaining: int = 0
    status: LotStatus = LotStatus.RECEIVED
    received_date: datetime | None = None
    expiry_date: datetime | None = None
    factory_id: str = ""
    raw_data: dict = field(default_factory=dict)


@dataclass
class EquipmentStatus:
    """Equipment / machine status from MES."""
    equipment_id: str
    equipment_type: str = ""
    production_line: str = ""
    state: EquipmentState = EquipmentState.IDLE
    current_program: str = ""
    last_maintenance: datetime | None = None
    uptime_hours: float = 0.0
    factory_id: str = ""
    raw_data: dict = field(default_factory=dict)


@dataclass
class TraceRecord:
    """Material traceability record from MES."""
    trace_id: str
    work_order_id: str = ""
    material_batch: str = ""
    component_lots: list[str] = field(default_factory=list)
    stations_passed: list[str] = field(default_factory=list)
    operators: list[str] = field(default_factory=list)
    start_time: datetime | None = None
    end_time: datetime | None = None
    factory_id: str = ""
    raw_data: dict = field(default_factory=dict)
