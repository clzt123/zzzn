"""adapters/mes/foxconn/adapter.py â?Foxconn MES real adapter (v1.0.0)

Real MES integration via httpx.AsyncClient with full resilience patterns.
All 11 protocol methods implemented. Each call wrapped in _call_with_resilience().
Bearer token auth, Foxconn-specific field mapping, factory_id propagation.

Configuration from environment:
    FOXCONN_MES_BASE_URL  â?API base URL
    FOXCONN_MES_API_KEY   â?Bearer token
    FOXCONN_MES_TIMEOUT   â?Request timeout seconds (default: 30)
"""
from __future__ import annotations

import os
from datetime import datetime
from typing import Any

import httpx

from services.adapters.mes.base import BaseMESAdapter
from services.adapters.mes.exceptions import (
    MESAuthenticationError,
    MESConnectionError,
    MESDataMappingError,
    MESRateLimitError,
    MESTimeoutError,
)
from services.adapters.mes.foxconn.field_mapping import (
    map_defect_category,
    map_equipment_state,
    map_lot_status,
)
from services.adapters.mes.models import (
    DefectRecord,
    EquipmentStatus,
    InspectionRecord,
    InspectionType,
    MaterialLot,
    TraceRecord,
    WorkOrder,
)


class FoxconnMESAdapter(BaseMESAdapter):
    """Foxconn MES real adapter â?production-grade HTTP integration."""

    def __init__(self, factory_id: str):
        super().__init__(
            adapter_name="foxconn",
            factory_id=factory_id,
            timeout_seconds=float(os.getenv("FOXCONN_MES_TIMEOUT", "30")),
            max_retries=3,
            circuit_breaker_threshold=5,
            circuit_breaker_recovery_seconds=60.0,
        )
        self._base_url = (os.getenv("FOXCONN_MES_BASE_URL", "") or "").rstrip("/")
        self._api_key = os.getenv("FOXCONN_MES_API_KEY", "")
        self._client: httpx.AsyncClient | None = None

    async def _get_client(self) -> httpx.AsyncClient:
        """Lazy-init httpx client with auth headers."""
        if self._client is None:
            self._client = httpx.AsyncClient(
                base_url=self._base_url,
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                    "X-Factory-Id": self._factory_id,
                },
                timeout=httpx.Timeout(self._timeout, connect=10.0),
            )
        return self._client

    async def close(self) -> None:
        """Close the HTTP client."""
        if self._client:
            await self._client.aclose()
            self._client = None

    # ── Helpers ────────────────────────────────────────────────────

    async def _get(self, path: str, params: dict | None = None) -> dict:
        """GET with resilience, returning parsed JSON."""
        async def _do():
            client = await self._get_client()
            resp = await client.get(path, params=params)
            return self._handle_response(resp)

        return await self._call_with_resilience(f"GET {path}", _do)

    async def _post(self, path: str, body: dict | None = None) -> dict:
        """POST with resilience, returning parsed JSON."""
        async def _do():
            client = await self._get_client()
            resp = await client.post(path, json=body)
            return self._handle_response(resp)

        return await self._call_with_resilience(f"POST {path}", _do)

    def _handle_response(self, resp: httpx.Response) -> dict:
        """Map HTTP status to exceptions; return parsed JSON on success."""
        if resp.status_code == 401:
            raise MESAuthenticationError(
                "Foxconn MES authentication failed",
                adapter_name=self._adapter_name,
                factory_id=self._factory_id,
            )
        if resp.status_code == 429:
            retry_after = resp.headers.get("Retry-After", "unknown")
            raise MESRateLimitError(
                f"Foxconn MES rate limited, retry after {retry_after}s",
                adapter_name=self._adapter_name,
                factory_id=self._factory_id,
            )
        if resp.status_code >= 500:
            raise MESConnectionError(
                f"Foxconn MES server error: {resp.status_code}",
                adapter_name=self._adapter_name,
                factory_id=self._factory_id,
            )
        if resp.status_code >= 400:
            raise MESConnectionError(
                f"Foxconn MES client error: {resp.status_code}",
                adapter_name=self._adapter_name,
                factory_id=self._factory_id,
            )
        return resp.json()

    @staticmethod
    def _parse_iso(ts: str | None) -> datetime | None:
        """Safely parse an ISO-8601 timestamp string."""
        if not ts:
            return None
        try:
            return datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            return None

    # ── Health / Metadata ─────────────────────────────────────────

    async def health_check(self) -> bool:
        try:
            await self._get("/health")
            return True
        except Exception:
            return False

    async def get_schema_version(self) -> str:
        return "foxconn-mes-v2.1"

    # ── Work Orders ───────────────────────────────────────────────

    async def get_work_order(self, work_order_id: str) -> WorkOrder:
        data = await self._get(f"/api/work-orders/{work_order_id}")
        return self._map_work_order(data)

    async def list_work_orders(
        self, production_line: str = "", limit: int = 100
    ) -> list[WorkOrder]:
        params: dict[str, Any] = {"limit": limit}
        if production_line:
            params["line"] = production_line
        data = await self._get("/api/work-orders", params=params)
        items = data if isinstance(data, list) else data.get("data", [])
        return [self._map_work_order(item) for item in items]

    def _map_work_order(self, raw: dict) -> WorkOrder:
        try:
            from services.adapters.mes.foxconn.field_mapping import (
                FOXCONN_WO_ID, FOXCONN_WO_PRODUCT, FOXCONN_WO_LINE,
                FOXCONN_WO_QTY_PLANNED, FOXCONN_WO_QTY_PRODUCED,
                FOXCONN_WO_STATUS, FOXCONN_WO_START, FOXCONN_WO_END,
                FOXCONN_WO_FACTORY,
            )
            return WorkOrder(
                work_order_id=str(raw.get(FOXCONN_WO_ID, "")),
                product_code=str(raw.get(FOXCONN_WO_PRODUCT, "")),
                production_line=str(raw.get(FOXCONN_WO_LINE, "")),
                quantity_planned=int(raw.get(FOXCONN_WO_QTY_PLANNED, 0)),
                quantity_produced=int(raw.get(FOXCONN_WO_QTY_PRODUCED, 0)),
                status=str(raw.get(FOXCONN_WO_STATUS, "open")),
                start_time=self._parse_iso(raw.get(FOXCONN_WO_START)),
                end_time=self._parse_iso(raw.get(FOXCONN_WO_END)),
                factory_id=str(raw.get(FOXCONN_WO_FACTORY, self._factory_id)),
                raw_data=raw,
            )
        except Exception as exc:
            raise MESDataMappingError(
                f"Failed to map work order: {exc}",
                adapter_name=self._adapter_name,
                factory_id=self._factory_id,
            )

    # ── Defects ───────────────────────────────────────────────────

    async def get_defect(self, defect_id: str) -> DefectRecord:
        data = await self._get(f"/api/defects/{defect_id}")
        return self._map_defect(data)

    async def list_defects(
        self, work_order_id: str = "", station: str = "", limit: int = 100
    ) -> list[DefectRecord]:
        params: dict[str, Any] = {"limit": limit}
        if work_order_id:
            params["workOrderId"] = work_order_id
        if station:
            params["station"] = station
        data = await self._get("/api/defects", params=params)
        items = data if isinstance(data, list) else data.get("data", [])
        return [self._map_defect(item) for item in items]

    def _map_defect(self, raw: dict) -> DefectRecord:
        try:
            from services.adapters.mes.foxconn.field_mapping import (
                FOXCONN_DEFECT_ID, FOXCONN_DEFECT_CODE, FOXCONN_DEFECT_STATION,
                FOXCONN_DEFECT_LINE, FOXCONN_DEFECT_WO, FOXCONN_DEFECT_BATCH,
                FOXCONN_DEFECT_EQUIP, FOXCONN_DEFECT_SYMPTOM, FOXCONN_DEFECT_SEVERITY,
                FOXCONN_DEFECT_TIME, FOXCONN_DEFECT_IMAGES, FOXCONN_DEFECT_FACTORY,
            )
            foxconn_code = str(raw.get(FOXCONN_DEFECT_CODE, ""))
            return DefectRecord(
                defect_id=str(raw.get(FOXCONN_DEFECT_ID, "")),
                defect_code=foxconn_code,
                category=map_defect_category(foxconn_code),
                station=str(raw.get(FOXCONN_DEFECT_STATION, "")),
                production_line=str(raw.get(FOXCONN_DEFECT_LINE, "")),
                work_order_id=str(raw.get(FOXCONN_DEFECT_WO, "")),
                material_batch=str(raw.get(FOXCONN_DEFECT_BATCH, "")),
                equipment_id=str(raw.get(FOXCONN_DEFECT_EQUIP, "")),
                symptom=str(raw.get(FOXCONN_DEFECT_SYMPTOM, "")),
                severity=str(raw.get(FOXCONN_DEFECT_SEVERITY, "minor")),
                detected_at=self._parse_iso(raw.get(FOXCONN_DEFECT_TIME)),
                image_urls=raw.get(FOXCONN_DEFECT_IMAGES, []) or [],
                factory_id=str(raw.get(FOXCONN_DEFECT_FACTORY, self._factory_id)),
                raw_data=raw,
            )
        except Exception as exc:
            raise MESDataMappingError(
                f"Failed to map defect: {exc}",
                adapter_name=self._adapter_name,
                factory_id=self._factory_id,
            )

    # ── Inspections ───────────────────────────────────────────────

    async def get_inspection(self, inspection_id: str) -> InspectionRecord:
        data = await self._get(f"/api/inspections/{inspection_id}")
        return self._map_inspection(data)

    async def list_inspections(
        self, work_order_id: str = "", inspection_type: str = "", limit: int = 100
    ) -> list[InspectionRecord]:
        params: dict[str, Any] = {"limit": limit}
        if work_order_id:
            params["workOrderId"] = work_order_id
        if inspection_type:
            params["inspectionType"] = inspection_type
        data = await self._get("/api/inspections", params=params)
        items = data if isinstance(data, list) else data.get("data", [])
        return [self._map_inspection(item) for item in items]

    def _map_inspection(self, raw: dict) -> InspectionRecord:
        try:
            from services.adapters.mes.foxconn.field_mapping import (
                FOXCONN_INSP_ID, FOXCONN_INSP_TYPE, FOXCONN_INSP_WO,
                FOXCONN_INSP_STATION, FOXCONN_INSP_TOTAL, FOXCONN_INSP_PASS,
                FOXCONN_INSP_FAIL, FOXCONN_INSP_YIELD, FOXCONN_INSP_DEFECTS,
                FOXCONN_INSP_TIME, FOXCONN_INSP_FACTORY,
            )
            insp_type_map = {
                "AOI": InspectionType.AOI,
                "SPI": InspectionType.SPI,
                "ICT": InspectionType.ICT,
                "FCT": InspectionType.FCT,
                "VISUAL": InspectionType.VISUAL,
                "XRAY": InspectionType.XRAY,
            }
            raw_type = str(raw.get(FOXCONN_INSP_TYPE, "AOI")).upper()
            return InspectionRecord(
                inspection_id=str(raw.get(FOXCONN_INSP_ID, "")),
                inspection_type=insp_type_map.get(raw_type, InspectionType.AOI),
                work_order_id=str(raw.get(FOXCONN_INSP_WO, "")),
                station=str(raw.get(FOXCONN_INSP_STATION, "")),
                total_units=int(raw.get(FOXCONN_INSP_TOTAL, 0)),
                pass_units=int(raw.get(FOXCONN_INSP_PASS, 0)),
                fail_units=int(raw.get(FOXCONN_INSP_FAIL, 0)),
                yield_rate=float(raw.get(FOXCONN_INSP_YIELD, 0.0)),
                defects_found=raw.get(FOXCONN_INSP_DEFECTS, []) or [],
                inspected_at=self._parse_iso(raw.get(FOXCONN_INSP_TIME)),
                factory_id=str(raw.get(FOXCONN_INSP_FACTORY, self._factory_id)),
                raw_data=raw,
            )
        except Exception as exc:
            raise MESDataMappingError(
                f"Failed to map inspection: {exc}",
                adapter_name=self._adapter_name,
                factory_id=self._factory_id,
            )

    # ── Material ──────────────────────────────────────────────────

    async def get_material_lot(self, lot_number: str) -> MaterialLot:
        data = await self._get(f"/api/material-lots/{lot_number}")
        return self._map_material_lot(data)

    def _map_material_lot(self, raw: dict) -> MaterialLot:
        try:
            from services.adapters.mes.foxconn.field_mapping import (
                FOXCONN_LOT_NUMBER, FOXCONN_LOT_MATERIAL, FOXCONN_LOT_SUPPLIER,
                FOXCONN_LOT_QTY_RECEIVED, FOXCONN_LOT_QTY_REMAINING,
                FOXCONN_LOT_STATUS, FOXCONN_LOT_RECEIVED, FOXCONN_LOT_EXPIRY,
                FOXCONN_LOT_FACTORY,
            )
            return MaterialLot(
                lot_number=str(raw.get(FOXCONN_LOT_NUMBER, "")),
                material_code=str(raw.get(FOXCONN_LOT_MATERIAL, "")),
                supplier_code=str(raw.get(FOXCONN_LOT_SUPPLIER, "")),
                quantity_received=int(raw.get(FOXCONN_LOT_QTY_RECEIVED, 0)),
                quantity_remaining=int(raw.get(FOXCONN_LOT_QTY_REMAINING, 0)),
                status=map_lot_status(str(raw.get(FOXCONN_LOT_STATUS, "RECEIVED"))),
                received_date=self._parse_iso(raw.get(FOXCONN_LOT_RECEIVED)),
                expiry_date=self._parse_iso(raw.get(FOXCONN_LOT_EXPIRY)),
                factory_id=str(raw.get(FOXCONN_LOT_FACTORY, self._factory_id)),
                raw_data=raw,
            )
        except Exception as exc:
            raise MESDataMappingError(
                f"Failed to map material lot: {exc}",
                adapter_name=self._adapter_name,
                factory_id=self._factory_id,
            )

    # ── Equipment ─────────────────────────────────────────────────

    async def get_equipment_status(self, equipment_id: str) -> EquipmentStatus:
        data = await self._get(f"/api/equipment/{equipment_id}")
        return self._map_equipment(data)

    async def list_equipment(
        self, production_line: str = ""
    ) -> list[EquipmentStatus]:
        params: dict[str, Any] = {}
        if production_line:
            params["line"] = production_line
        data = await self._get("/api/equipment", params=params)
        items = data if isinstance(data, list) else data.get("data", [])
        return [self._map_equipment(item) for item in items]

    def _map_equipment(self, raw: dict) -> EquipmentStatus:
        try:
            from services.adapters.mes.foxconn.field_mapping import (
                FOXCONN_EQ_ID, FOXCONN_EQ_TYPE, FOXCONN_EQ_LINE,
                FOXCONN_EQ_STATE, FOXCONN_EQ_PROGRAM, FOXCONN_EQ_MAINT,
                FOXCONN_EQ_UPTIME, FOXCONN_EQ_FACTORY,
            )
            return EquipmentStatus(
                equipment_id=str(raw.get(FOXCONN_EQ_ID, "")),
                equipment_type=str(raw.get(FOXCONN_EQ_TYPE, "")),
                production_line=str(raw.get(FOXCONN_EQ_LINE, "")),
                state=map_equipment_state(str(raw.get(FOXCONN_EQ_STATE, "IDLE"))),
                current_program=str(raw.get(FOXCONN_EQ_PROGRAM, "")),
                last_maintenance=self._parse_iso(raw.get(FOXCONN_EQ_MAINT)),
                uptime_hours=float(raw.get(FOXCONN_EQ_UPTIME, 0.0)),
                factory_id=str(raw.get(FOXCONN_EQ_FACTORY, self._factory_id)),
                raw_data=raw,
            )
        except Exception as exc:
            raise MESDataMappingError(
                f"Failed to map equipment status: {exc}",
                adapter_name=self._adapter_name,
                factory_id=self._factory_id,
            )

    # ── Traceability ──────────────────────────────────────────────

    async def trace_material(self, lot_number: str) -> list[TraceRecord]:
        data = await self._get(f"/api/trace/{lot_number}")
        items = data if isinstance(data, list) else data.get("data", [])
        return [self._map_trace(item) for item in items]

    def _map_trace(self, raw: dict) -> TraceRecord:
        try:
            from services.adapters.mes.foxconn.field_mapping import (
                FOXCONN_TRACE_ID, FOXCONN_TRACE_WO, FOXCONN_TRACE_BATCH,
                FOXCONN_TRACE_COMPS, FOXCONN_TRACE_STATIONS, FOXCONN_TRACE_OPS,
                FOXCONN_TRACE_START, FOXCONN_TRACE_END, FOXCONN_TRACE_FACTORY,
            )
            return TraceRecord(
                trace_id=str(raw.get(FOXCONN_TRACE_ID, "")),
                work_order_id=str(raw.get(FOXCONN_TRACE_WO, "")),
                material_batch=str(raw.get(FOXCONN_TRACE_BATCH, "")),
                component_lots=raw.get(FOXCONN_TRACE_COMPS, []) or [],
                stations_passed=raw.get(FOXCONN_TRACE_STATIONS, []) or [],
                operators=raw.get(FOXCONN_TRACE_OPS, []) or [],
                start_time=self._parse_iso(raw.get(FOXCONN_TRACE_START)),
                end_time=self._parse_iso(raw.get(FOXCONN_TRACE_END)),
                factory_id=str(raw.get(FOXCONN_TRACE_FACTORY, self._factory_id)),
                raw_data=raw,
            )
        except Exception as exc:
            raise MESDataMappingError(
                f"Failed to map trace record: {exc}",
                adapter_name=self._adapter_name,
                factory_id=self._factory_id,
            )
