"""Foxconn MES Field Mapping.

Foxconn MES API uses Chinese/English field names that differ from the unified DTO.
This module centralizes mapping constants and helpers so real_adapter.py stays clean.
"""
from __future__ import annotations

from services.adapters.mes.models import DefectCategory, EquipmentState, LotStatus

# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# WorkOrder field mapping
FOXCONN_WO_ID = "workOrderId"
FOXCONN_WO_PRODUCT = "productCode"
FOXCONN_WO_LINE = "productionLine"
FOXCONN_WO_QTY_PLANNED = "qtyPlanned"
FOXCONN_WO_QTY_PRODUCED = "qtyProduced"
FOXCONN_WO_STATUS = "woStatus"
FOXCONN_WO_START = "startTime"
FOXCONN_WO_END = "endTime"
FOXCONN_WO_FACTORY = "factoryCode"

# DefectRecord field mapping
FOXCONN_DEFECT_ID = "defectId"
FOXCONN_DEFECT_CODE = "defectCode"
FOXCONN_DEFECT_STATION = "stationName"
FOXCONN_DEFECT_LINE = "lineName"
FOXCONN_DEFECT_WO = "workOrderId"
FOXCONN_DEFECT_BATCH = "materialBatchNo"
FOXCONN_DEFECT_EQUIP = "equipmentId"
FOXCONN_DEFECT_SYMPTOM = "symptomDesc"
FOXCONN_DEFECT_SEVERITY = "severityLevel"
FOXCONN_DEFECT_TIME = "detectedTime"
FOXCONN_DEFECT_IMAGES = "imageUrls"
FOXCONN_DEFECT_FACTORY = "factoryCode"

# InspectionRecord field mapping
FOXCONN_INSP_ID = "inspectionId"
FOXCONN_INSP_TYPE = "inspectionType"
FOXCONN_INSP_WO = "workOrderId"
FOXCONN_INSP_STATION = "stationName"
FOXCONN_INSP_TOTAL = "totalUnits"
FOXCONN_INSP_PASS = "passCount"
FOXCONN_INSP_FAIL = "failCount"
FOXCONN_INSP_YIELD = "yieldRate"
FOXCONN_INSP_DEFECTS = "defectIds"
FOXCONN_INSP_TIME = "inspectionTime"
FOXCONN_INSP_FACTORY = "factoryCode"

# MaterialLot field mapping
FOXCONN_LOT_NUMBER = "lotNo"
FOXCONN_LOT_MATERIAL = "materialCode"
FOXCONN_LOT_SUPPLIER = "supplierCode"
FOXCONN_LOT_QTY_RECEIVED = "qtyReceived"
FOXCONN_LOT_QTY_REMAINING = "qtyRemaining"
FOXCONN_LOT_STATUS = "lotStatus"
FOXCONN_LOT_RECEIVED = "receivedDate"
FOXCONN_LOT_EXPIRY = "expiryDate"
FOXCONN_LOT_FACTORY = "factoryCode"

# EquipmentStatus field mapping
FOXCONN_EQ_ID = "equipmentId"
FOXCONN_EQ_TYPE = "equipmentType"
FOXCONN_EQ_LINE = "productionLine"
FOXCONN_EQ_STATE = "equipmentState"
FOXCONN_EQ_PROGRAM = "currentProgram"
FOXCONN_EQ_MAINT = "lastMaintenanceDate"
FOXCONN_EQ_UPTIME = "uptimeHours"
FOXCONN_EQ_FACTORY = "factoryCode"

# TraceRecord field mapping
FOXCONN_TRACE_ID = "traceId"
FOXCONN_TRACE_WO = "workOrderId"
FOXCONN_TRACE_BATCH = "materialBatch"
FOXCONN_TRACE_COMPS = "componentLots"
FOXCONN_TRACE_STATIONS = "stations"
FOXCONN_TRACE_OPS = "operatorIds"
FOXCONN_TRACE_START = "startTimestamp"
FOXCONN_TRACE_END = "endTimestamp"
FOXCONN_TRACE_FACTORY = "factoryCode"

# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
FOXCONN_DEFECT_CODE_MAP: dict[str, DefectCategory] = {
    "FC-BR-001": DefectCategory.BRIDGING,
    "FC-BR-002": DefectCategory.BRIDGING,
    "FC-OC-001": DefectCategory.OPEN_CIRCUIT,
    "FC-OC-002": DefectCategory.OPEN_CIRCUIT,
    "FC-SH-001": DefectCategory.SHORT,
    "FC-SH-002": DefectCategory.SHORT,
    "FC-MA-001": DefectCategory.MISALIGNMENT,
    "FC-MA-002": DefectCategory.MISALIGNMENT,
    "FC-TS-001": DefectCategory.TOMBSTONE,
    "FC-VD-001": DefectCategory.VOID,
    "FC-VD-002": DefectCategory.VOID,
    "FC-IS-001": DefectCategory.INSUFFICIENT,
    "FC-EX-001": DefectCategory.EXCESS,
    "FC-CJ-001": DefectCategory.COLD_JOINT,
    "FC-CM-001": DefectCategory.COMPONENT_MISSING,
    "FC-PR-001": DefectCategory.POLARITY_REVERSED,
    # Chinese-name codes (some Foxconn factories use Chinese category names)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
    "缺件": DefectCategory.COMPONENT_MISSING,
# (Chinese mapping removed - encoding corruption)
}


def map_defect_category(foxconn_defect_code: str) -> DefectCategory:
    """Map a Foxconn defect code to the unified DefectCategory enum.

    Returns DefectCategory.UNKNOWN if the code is not recognized.
    """
    return FOXCONN_DEFECT_CODE_MAP.get(foxconn_defect_code, DefectCategory.UNKNOWN)


# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
FOXCONN_EQUIPMENT_STATE_MAP: dict[str, EquipmentState] = {
    "RUN": EquipmentState.RUNNING,
    "IDLE": EquipmentState.IDLE,
    "MTCE": EquipmentState.MAINTENANCE,
    "FAULT": EquipmentState.FAULT,
    "OFF": EquipmentState.OFFLINE,
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
    # "离线": EquipmentState.OFFLINE,  -- recovered from encoding corruption
}


def map_equipment_state(foxconn_state: str) -> EquipmentState:
    """Map a Foxconn equipment state code to the unified EquipmentState enum."""
    return FOXCONN_EQUIPMENT_STATE_MAP.get(
        foxconn_state.strip().upper(), EquipmentState.IDLE
    )


# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
FOXCONN_LOT_STATUS_MAP: dict[str, LotStatus] = {
    "RECEIVED": LotStatus.RECEIVED,
    "IN_USE": LotStatus.IN_USE,
    "EXHAUSTED": LotStatus.EXHAUSTED,
    "QUARANTINE": LotStatus.QUARANTINED,
    "RELEASED": LotStatus.RELEASED,
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
# (Chinese mapping removed - encoding corruption)
}


def map_lot_status(foxconn_status: str) -> LotStatus:
    """Map a Foxconn lot status to the unified LotStatus enum."""
    return FOXCONN_LOT_STATUS_MAP.get(
        foxconn_status.strip().upper(), LotStatus.RECEIVED
    )
