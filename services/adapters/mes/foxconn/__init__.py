"""adapters/mes/foxconn â?Foxconn MES real adapter (v1.0.0)

Full httpx-based implementation with resilience patterns.
All 11 MES protocol methods mapped to Foxconn MES API endpoints.
"""
from services.adapters.mes.foxconn.adapter import FoxconnMESAdapter
from services.adapters.mes.foxconn.field_mapping import (
    map_defect_category,
    map_equipment_state,
    map_lot_status,
)

__all__ = [
    "FoxconnMESAdapter",
    "map_defect_category",
    "map_equipment_state",
    "map_lot_status",
]
