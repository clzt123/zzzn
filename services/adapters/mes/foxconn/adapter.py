"""Foxconn MES adapter with full resilience patterns (circuit breaker, retry, timeout)."""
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
    """Foxconn MES adapter with full resilience patterns.

    Reads API configuration from environment variables:
        FOXCONN_MES_BASE_URL - API base URL
        FOXCONN_MES_API_KEY  - Bearer authentication token
        FOXCONN_MES_TIMEOUT  - Request timeout in seconds, default 30

    Args:
        factory_id: Bound factory identifier.
    """

    def __init__(self, factory_id: str = "lonhua"):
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
        """懒初始化 httpx 异步客户端，配置认证头和超时设置。

        Returns:
            httpx.AsyncClient: 配置好的 HTTP 异步客户端。
        """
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
        """发送带弹性的 GET 请求，返回解析后的 JSON。

        Args:
            path: API 路径。
            params: 可选的查询参数字典。

        Returns:
            dict: 解析后的 JSON 响应。

        Raises:
            MESAdapterError: 请求失败时抛出相应异常。
        """
        async def _do():
            client = await self._get_client()
            resp = await client.get(path, params=params)
            return self._handle_response(resp)

        return await self._call_with_resilience(f"GET {path}", _do)

    async def _post(self, path: str, body: dict | None = None) -> dict:
        """发送带弹性的 POST 请求，返回解析后的 JSON。

        Args:
            path: API 路径。
            body: 可选的请求体字典。

        Returns:
            dict: 解析后的 JSON 响应。

        Raises:
            MESAdapterError: 请求失败时抛出相应异常。
        """
        async def _do():
            client = await self._get_client()
            resp = await client.post(path, json=body)
            return self._handle_response(resp)

        return await self._call_with_resilience(f"POST {path}", _do)

    def _handle_response(self, resp: httpx.Response) -> dict:
        """将 HTTP 状态码映射为异常，成功时返回解析后的 JSON。

        Args:
            resp: httpx 响应对象。

        Returns:
            dict: 解析后的 JSON 响应体。

        Raises:
            MESAuthenticationError: HTTP 401 认证失败。
            MESRateLimitError: HTTP 429 请求频率超限。
            MESConnectionError: HTTP 4xx/5xx 客户端或服务端错误。
        """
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
        """安全地解析 ISO-8601 格式的时间戳字符串。

        Args:
            ts: ISO-8601 格式的时间戳字符串，可为 None。

        Returns:
            datetime | None: 解析后的 datetime 对象，解析失败或输入为 None 时返回 None。
        """
        if not ts:
            return None
        try:
            return datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except (ValueError, TypeError):
            return None

    # ── Health / Metadata ─────────────────────────────────────────

    async def health_check(self) -> bool:
        """检查 Foxconn MES API 的可达性和认证状态。

        Returns:
            bool: API 可达且认证成功返回 True，否则返回 False。
        """
        try:
            await self._get("/health")
            return True
        except Exception:
            return False

    async def get_schema_version(self) -> str:
        """返回 Foxconn MES API 的模式版本。

        Returns:
            str: API 模式版本字符串。
        """
        return "foxconn-mes-v2.1"

    # ── Work Orders ───────────────────────────────────────────────

    async def get_work_order(self, work_order_id: str) -> WorkOrder:
        """根据工单 ID 获取单个工单详情。

        Args:
            work_order_id: 工单标识符。

        Returns:
            WorkOrder: 工单 DTO 对象。
        """
        data = await self._get(f"/api/work-orders/{work_order_id}")
        return self._map_work_order(data)

    async def list_work_orders(
        self, production_line: str = "", limit: int = 100
    ) -> list[WorkOrder]:
        """列出活跃的工单，可按产线过滤。

        Args:
            production_line: 产线名称，为空时不过滤。
            limit: 返回的最大记录数，默认 100。

        Returns:
            list[WorkOrder]: 工单 DTO 列表。
        """
        params: dict[str, Any] = {"limit": limit}
        if production_line:
            params["line"] = production_line
        data = await self._get("/api/work-orders", params=params)
        items = data if isinstance(data, list) else data.get("data", [])
        return [self._map_work_order(item) for item in items]

    def _map_work_order(self, raw: dict) -> WorkOrder:
        """将 Foxconn MES 原始工单数据映射为统一 WorkOrder DTO。

        Args:
            raw: Foxconn MES API 返回的原始 JSON 字典。

        Returns:
            WorkOrder: 统一工单 DTO 对象。

        Raises:
            MESDataMappingError: 字段映射失败时抛出。
        """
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
        """根据缺陷 ID 获取单个缺陷记录。

        Args:
            defect_id: 缺陷标识符。

        Returns:
            DefectRecord: 缺陷记录 DTO 对象。
        """
        data = await self._get(f"/api/defects/{defect_id}")
        return self._map_defect(data)

    async def list_defects(
        self, work_order_id: str = "", station: str = "", limit: int = 100
    ) -> list[DefectRecord]:
        """列出缺陷记录，可按工单或工位过滤。

        Args:
            work_order_id: 工单 ID 过滤条件，为空时不过滤。
            station: 工位名称过滤条件，为空时不过滤。
            limit: 返回的最大记录数，默认 100。

        Returns:
            list[DefectRecord]: 缺陷记录 DTO 列表。
        """
        params: dict[str, Any] = {"limit": limit}
        if work_order_id:
            params["workOrderId"] = work_order_id
        if station:
            params["station"] = station
        data = await self._get("/api/defects", params=params)
        items = data if isinstance(data, list) else data.get("data", [])
        return [self._map_defect(item) for item in items]

    def _map_defect(self, raw: dict) -> DefectRecord:
        """将 Foxconn MES 原始缺陷数据映射为统一 DefectRecord DTO。

        Args:
            raw: Foxconn MES API 返回的原始 JSON 字典。

        Returns:
            DefectRecord: 统一缺陷记录 DTO 对象。

        Raises:
            MESDataMappingError: 字段映射失败时抛出。
        """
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
        """根据检验 ID 获取单个检验记录。

        Args:
            inspection_id: 检验记录标识符。

        Returns:
            InspectionRecord: 检验记录 DTO 对象。
        """
        data = await self._get(f"/api/inspections/{inspection_id}")
        return self._map_inspection(data)

    async def list_inspections(
        self, work_order_id: str = "", inspection_type: str = "", limit: int = 100
    ) -> list[InspectionRecord]:
        """列出检验记录，可按工单或检验类型过滤。

        Args:
            work_order_id: 工单 ID 过滤条件，为空时不过滤。
            inspection_type: 检验类型过滤条件（AOI、SPI 等），为空时不过滤。
            limit: 返回的最大记录数，默认 100。

        Returns:
            list[InspectionRecord]: 检验记录 DTO 列表。
        """
        params: dict[str, Any] = {"limit": limit}
        if work_order_id:
            params["workOrderId"] = work_order_id
        if inspection_type:
            params["inspectionType"] = inspection_type
        data = await self._get("/api/inspections", params=params)
        items = data if isinstance(data, list) else data.get("data", [])
        return [self._map_inspection(item) for item in items]

    def _map_inspection(self, raw: dict) -> InspectionRecord:
        """将 Foxconn MES 原始检验数据映射为统一 InspectionRecord DTO。

        Args:
            raw: Foxconn MES API 返回的原始 JSON 字典。

        Returns:
            InspectionRecord: 统一检验记录 DTO 对象。

        Raises:
            MESDataMappingError: 字段映射失败时抛出。
        """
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
        """根据批次号获取物料批次信息。

        Args:
            lot_number: 物料批次号。

        Returns:
            MaterialLot: 物料批次 DTO 对象。
        """
        data = await self._get(f"/api/material-lots/{lot_number}")
        return self._map_material_lot(data)

    def _map_material_lot(self, raw: dict) -> MaterialLot:
        """将 Foxconn MES 原始物料批次数据映射为统一 MaterialLot DTO。

        Args:
            raw: Foxconn MES API 返回的原始 JSON 字典。

        Returns:
            MaterialLot: 统一物料批次 DTO 对象。

        Raises:
            MESDataMappingError: 字段映射失败时抛出。
        """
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
        """获取指定设备的当前状态。

        Args:
            equipment_id: 设备标识符。

        Returns:
            EquipmentStatus: 设备状态 DTO 对象。
        """
        data = await self._get(f"/api/equipment/{equipment_id}")
        return self._map_equipment(data)

    async def list_equipment(
        self, production_line: str = ""
    ) -> list[EquipmentStatus]:
        """列出设备状态，可按产线过滤。

        Args:
            production_line: 产线名称，为空时返回所有设备。

        Returns:
            list[EquipmentStatus]: 设备状态 DTO 列表。
        """
        params: dict[str, Any] = {}
        if production_line:
            params["line"] = production_line
        data = await self._get("/api/equipment", params=params)
        items = data if isinstance(data, list) else data.get("data", [])
        return [self._map_equipment(item) for item in items]

    def _map_equipment(self, raw: dict) -> EquipmentStatus:
        """将 Foxconn MES 原始设备数据映射为统一 EquipmentStatus DTO。

        Args:
            raw: Foxconn MES API 返回的原始 JSON 字典。

        Returns:
            EquipmentStatus: 统一设备状态 DTO 对象。

        Raises:
            MESDataMappingError: 字段映射失败时抛出。
        """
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
        """追溯物料批次在整个生产过程中的流转记录。

        Args:
            lot_number: 物料批次号。

        Returns:
            list[TraceRecord]: 物料追溯记录列表。
        """
        data = await self._get(f"/api/trace/{lot_number}")
        items = data if isinstance(data, list) else data.get("data", [])
        return [self._map_trace(item) for item in items]

    def _map_trace(self, raw: dict) -> TraceRecord:
        """将 Foxconn MES 原始追溯数据映射为统一 TraceRecord DTO。

        Args:
            raw: Foxconn MES API 返回的原始 JSON 字典。

        Returns:
            TraceRecord: 统一追溯记录 DTO 对象。

        Raises:
            MESDataMappingError: 字段映射失败时抛出。
        """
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
