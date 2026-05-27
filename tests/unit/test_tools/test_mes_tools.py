"""tests/unit/test_tools/test_mes_tools.py — Tests for MES integration tools"""

import pytest
from unittest.mock import AsyncMock

from common.exceptions import PermissionException
from domain.quality.enums import UserRole
from tools.base import RetryPolicy
from tools.registry import ToolRegistry, ToolExecutionContext

from tools.mes_tools.work_order_query import (
    WorkOrderQueryInput,
    work_order_query_tool_func,
    register_work_order_query_tool,
)
from tools.mes_tools.material_batch_query import (
    MaterialBatchQueryInput,
    material_batch_query_tool_func,
    register_material_batch_query_tool,
)
from tools.mes_tools.equipment_status import (
    EquipmentStatusInput,
    equipment_status_tool_func,
    register_equipment_status_tool,
)


@pytest.fixture(autouse=True)
def _clear_registry():
    """Ensure a clean registry before every test."""
    ToolRegistry.clear()
    yield
    ToolRegistry.clear()


# ---------------------------------------------------------------------------
# Work Order Query Tool Tests
# ---------------------------------------------------------------------------

class TestWorkOrderQueryTool:
    def test_register_successful(self):
        register_work_order_query_tool()
        tool = ToolRegistry.get("mes.work_order_query")
        assert tool.name == "mes.work_order_query"
        assert tool.category == "mes"
        assert tool.purity == "external"
        assert UserRole.PQE in tool.required_roles
        assert UserRole.SQE in tool.required_roles
        assert UserRole.NPI_ENGINEER in tool.required_roles
        assert UserRole.ADMIN in tool.required_roles
        assert tool.parameter_schema is WorkOrderQueryInput
        assert tool.timeout_ms == 15000
        assert tool.cache_enabled is False

    def test_retry_policy_set(self):
        register_work_order_query_tool()
        tool = ToolRegistry.get("mes.work_order_query")
        assert tool.retry_policy is not None
        assert tool.retry_policy.max_retries == 3
        assert tool.retry_policy.backoff_factor == 2.0
        assert tool.retry_policy.max_delay_seconds == 30.0

    def test_purity_is_external(self):
        register_work_order_query_tool()
        tool = ToolRegistry.get("mes.work_order_query")
        assert tool.purity == "external"

    def test_input_schema_valid(self):
        params = WorkOrderQueryInput(wo_number="WO-2025-00123")
        assert params.wo_number == "WO-2025-00123"

    def test_input_schema_rejects_short_wo_number(self):
        with pytest.raises(Exception):
            WorkOrderQueryInput(wo_number="A")  # min_length=3

    @pytest.mark.asyncio
    async def test_execute_with_mock_service(self):
        register_work_order_query_tool()
        mock_mes = AsyncMock()
        mock_mes.get_work_order.return_value = {
            "wo_number": "WO-2025-00123",
            "product": "PCB-A-Main",
            "status": "in_progress",
        }

        params = WorkOrderQueryInput(wo_number="WO-2025-00123")
        result = await work_order_query_tool_func(
            params, user_id="u1", factory_id="lonhua", mes_service=mock_mes
        )

        mock_mes.get_work_order.assert_called_once_with("WO-2025-00123")
        assert result["wo_number"] == "WO-2025-00123"
        assert result["status"] == "in_progress"

    @pytest.mark.asyncio
    async def test_execute_no_service_returns_placeholder(self):
        params = WorkOrderQueryInput(wo_number="WO-123")
        result = await work_order_query_tool_func(
            params, user_id="u1", factory_id="lonhua"
        )
        assert result == {"status": "not_implemented", "message": "Service wiring in Phase 7"}

    @pytest.mark.asyncio
    async def test_execute_permission_denied(self):
        register_work_order_query_tool()
        context = ToolExecutionContext(
            user_id="operator1",
            factory_id="lonhua",
            user_roles=[UserRole.OPERATOR],
        )
        with pytest.raises(PermissionException) as exc_info:
            await ToolRegistry.execute(
                "mes.work_order_query",
                {"wo_number": "WO-123"},
                context,
            )
        assert exc_info.value.code == "TOOL_DENIED"


# ---------------------------------------------------------------------------
# Material Batch Query Tool Tests
# ---------------------------------------------------------------------------

class TestMaterialBatchQueryTool:
    def test_register_successful(self):
        register_material_batch_query_tool()
        tool = ToolRegistry.get("mes.material_batch_query")
        assert tool.name == "mes.material_batch_query"
        assert tool.category == "mes"
        assert tool.purity == "external"
        assert tool.required_roles == [UserRole.PQE, UserRole.SQE, UserRole.ADMIN]
        assert tool.parameter_schema is MaterialBatchQueryInput

    def test_retry_policy_set(self):
        register_material_batch_query_tool()
        tool = ToolRegistry.get("mes.material_batch_query")
        assert tool.retry_policy is not None
        assert tool.retry_policy.max_retries == 3
        assert tool.retry_policy.backoff_factor == 2.0
        assert tool.retry_policy.max_delay_seconds == 30.0

    def test_purity_is_external(self):
        register_material_batch_query_tool()
        tool = ToolRegistry.get("mes.material_batch_query")
        assert tool.purity == "external"

    def test_input_schema_valid(self):
        params = MaterialBatchQueryInput(batch_number="BAT-2025-0042")
        assert params.batch_number == "BAT-2025-0042"

    def test_input_schema_rejects_short_batch(self):
        with pytest.raises(Exception):
            MaterialBatchQueryInput(batch_number="AB")  # min_length=3

    @pytest.mark.asyncio
    async def test_execute_with_mock_service(self):
        register_material_batch_query_tool()
        mock_mes = AsyncMock()
        mock_mes.get_material_batch.return_value = {
            "batch_number": "BAT-2025-0042",
            "supplier": "Foxconn-SZ",
            "status": "inspected",
        }

        params = MaterialBatchQueryInput(batch_number="BAT-2025-0042")
        result = await material_batch_query_tool_func(
            params, user_id="u1", factory_id="lonhua", mes_service=mock_mes
        )

        mock_mes.get_material_batch.assert_called_once_with("BAT-2025-0042")
        assert result["batch_number"] == "BAT-2025-0042"
        assert result["supplier"] == "Foxconn-SZ"


# ---------------------------------------------------------------------------
# Equipment Status Tool Tests
# ---------------------------------------------------------------------------

class TestEquipmentStatusTool:
    def test_register_successful(self):
        register_equipment_status_tool()
        tool = ToolRegistry.get("mes.equipment_status")
        assert tool.name == "mes.equipment_status"
        assert tool.category == "mes"
        assert tool.purity == "external"
        assert UserRole.PQE in tool.required_roles
        assert UserRole.QUALITY_SUPERVISOR in tool.required_roles
        assert tool.parameter_schema is EquipmentStatusInput
        assert tool.timeout_ms == 10000

    def test_retry_policy_set(self):
        register_equipment_status_tool()
        tool = ToolRegistry.get("mes.equipment_status")
        assert tool.retry_policy is not None
        assert tool.retry_policy.max_retries == 2
        assert tool.retry_policy.backoff_factor == 1.5
        assert tool.retry_policy.max_delay_seconds == 15.0

    def test_purity_is_external(self):
        register_equipment_status_tool()
        tool = ToolRegistry.get("mes.equipment_status")
        assert tool.purity == "external"

    def test_input_schema_valid(self):
        params = EquipmentStatusInput(equipment_code="EQ-AOI-03")
        assert params.equipment_code == "EQ-AOI-03"

    def test_input_schema_rejects_short_code(self):
        with pytest.raises(Exception):
            EquipmentStatusInput(equipment_code="A")  # min_length=2

    @pytest.mark.asyncio
    async def test_execute_with_mock_service(self):
        register_equipment_status_tool()
        mock_mes = AsyncMock()
        mock_mes.get_equipment_status.return_value = {
            "equipment_code": "EQ-AOI-03",
            "status": "running",
            "uptime_pct": 99.2,
        }

        params = EquipmentStatusInput(equipment_code="EQ-AOI-03")
        result = await equipment_status_tool_func(
            params, user_id="u1", factory_id="lonhua", mes_service=mock_mes
        )

        mock_mes.get_equipment_status.assert_called_once_with("EQ-AOI-03")
        assert result["equipment_code"] == "EQ-AOI-03"
        assert result["status"] == "running"
