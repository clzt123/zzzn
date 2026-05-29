"""tests/unit/test_tools/test_graph_tools.py — Tests for graph tools"""

import pytest
from unittest.mock import AsyncMock

from common.exceptions import PermissionException
from domain.quality.enums import UserRole
from tools.base import ToolDefinition
from tools.registry import ToolRegistry, ToolExecutionContext

from tools.graph_tools.batch_trace import (
    BatchTraceInput,
    batch_trace_tool_func,
    register_batch_trace_tool,
)
from tools.graph_tools.similar_defects import (
    SimilarDefectsInput,
    similar_defects_tool_func,
    register_similar_defects_tool,
)
from tools.graph_tools.equipment_risk import (
    EquipmentRiskInput,
    equipment_risk_tool_func,
    register_equipment_risk_tool,
)


@pytest.fixture(autouse=True)
def _clear_registry():
    """Ensure a clean registry before every test."""
    ToolRegistry.clear()
    yield
    ToolRegistry.clear()


# ---------------------------------------------------------------------------
# Batch Trace Tool Tests
# ---------------------------------------------------------------------------

class TestBatchTraceTool:
    def test_register_successful(self):
        register_batch_trace_tool()
        tool = ToolRegistry.get("graph.batch_trace")
        assert tool is not None
        assert tool.name == "graph.batch_trace"
        assert tool.category == "graph"
        assert tool.purity == "readonly"
        assert tool.cache_enabled is True
        assert tool.cache_ttl == 300
        assert tool.required_roles == [
            UserRole.PQE, UserRole.SQE, UserRole.ADMIN, UserRole.QUALITY_SUPERVISOR,
        ]
        assert tool.parameter_schema is BatchTraceInput
        assert tool.timeout_ms == 15000
        assert tool.retry_policy is None
        assert "trace" in tool.tags

    def test_input_schema_valid(self):
        params = BatchTraceInput(batch_number="BN-2025-001")
        assert params.batch_number == "BN-2025-001"
        assert params.max_depth == 3  # default

    def test_input_schema_with_max_depth(self):
        params = BatchTraceInput(batch_number="BN-2025-001", max_depth=5)
        assert params.max_depth == 5

    def test_input_schema_rejects_max_depth_too_low(self):
        with pytest.raises(Exception):
            BatchTraceInput(batch_number="BN-2025-001", max_depth=0)

    def test_input_schema_rejects_max_depth_too_high(self):
        with pytest.raises(Exception):
            BatchTraceInput(batch_number="BN-2025-001", max_depth=6)

    def test_input_schema_rejects_empty_batch_number(self):
        with pytest.raises(Exception):
            BatchTraceInput(batch_number="")

    @pytest.mark.asyncio
    async def test_execute_with_mock_service(self):
        register_batch_trace_tool()
        mock_graph = AsyncMock()
        mock_graph.trace_batch.return_value = [
            {"batch_number": "BN-001", "depth": 1, "product": "PCB-A"},
            {"batch_number": "BN-001", "depth": 2, "product": "PCB-B"},
        ]

        params = BatchTraceInput(batch_number="BN-001")
        result = await batch_trace_tool_func(
            params, user_id="u1", factory_id="lonhua", graph_service=mock_graph
        )

        mock_graph.trace_batch.assert_called_once_with("BN-001")
        assert len(result) == 2
        assert result[0]["product"] == "PCB-A"

    @pytest.mark.asyncio
    async def test_execute_no_service_returns_placeholder(self):
        params = BatchTraceInput(batch_number="BN-001")
        result = await batch_trace_tool_func(
            params, user_id="u1", factory_id="lonhua"
        )
        assert result == [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]

    @pytest.mark.asyncio
    async def test_execute_permission_denied(self):
        register_batch_trace_tool()
        context = ToolExecutionContext(
            user_id="operator1",
            factory_id="lonhua",
            user_roles=[UserRole.OPERATOR],
        )
        with pytest.raises(PermissionException) as exc_info:
            await ToolRegistry.execute("graph.batch_trace", {"batch_number": "BN-001"}, context)
        assert exc_info.value.code == "TOOL_DENIED"


# ---------------------------------------------------------------------------
# Similar Defects Tool Tests
# ---------------------------------------------------------------------------

class TestSimilarDefectsTool:
    def test_register_successful(self):
        register_similar_defects_tool()
        tool = ToolRegistry.get("graph.similar_defects")
        assert tool.name == "graph.similar_defects"
        assert tool.category == "graph"
        assert tool.purity == "readonly"
        assert tool.required_roles == [
            UserRole.PQE, UserRole.SQE, UserRole.ADMIN,
        ]
        assert tool.parameter_schema is SimilarDefectsInput
        assert "similarity" in tool.tags

    def test_input_schema_valid(self):
        params = SimilarDefectsInput(defect_type="bridging", station="SMT-L1")
        assert params.defect_type == "bridging"
        assert params.station == "SMT-L1"
        assert params.limit == 10  # default

    def test_input_schema_with_custom_limit(self):
        params = SimilarDefectsInput(defect_type="short", station="AOI-2", limit=25)
        assert params.limit == 25

    def test_input_schema_rejects_limit_too_low(self):
        with pytest.raises(Exception):
            SimilarDefectsInput(defect_type="x", station="y", limit=0)

    def test_input_schema_rejects_limit_too_high(self):
        with pytest.raises(Exception):
            SimilarDefectsInput(defect_type="x", station="y", limit=51)

    def test_input_schema_rejects_empty_defect_type(self):
        with pytest.raises(Exception):
            SimilarDefectsInput(defect_type="", station="SMT-L1")

    def test_input_schema_rejects_empty_station(self):
        with pytest.raises(Exception):
            SimilarDefectsInput(defect_type="bridging", station="")

    @pytest.mark.asyncio
    async def test_execute_with_mock_service(self):
        register_similar_defects_tool()
        mock_graph = AsyncMock()
        mock_graph.find_similar_defects.return_value = [
            {"defect_id": "D001", "similarity_score": 0.95},
            {"defect_id": "D002", "similarity_score": 0.87},
        ]

        params = SimilarDefectsInput(defect_type="bridging", station="SMT-L1", limit=10)
        result = await similar_defects_tool_func(
            params, user_id="u1", factory_id="lonhua", graph_service=mock_graph
        )

        mock_graph.find_similar_defects.assert_called_once_with("bridging", "SMT-L1", 10)
        assert len(result) == 2
        assert result[0]["similarity_score"] == 0.95


# ---------------------------------------------------------------------------
# Equipment Risk Tool Tests
# ---------------------------------------------------------------------------

class TestEquipmentRiskTool:
    def test_register_successful(self):
        register_equipment_risk_tool()
        tool = ToolRegistry.get("graph.equipment_risk")
        assert tool.name == "graph.equipment_risk"
        assert tool.category == "graph"
        assert tool.purity == "readonly"
        assert tool.required_roles == [
            UserRole.PQE, UserRole.SQE, UserRole.ADMIN, UserRole.QUALITY_SUPERVISOR,
        ]
        assert tool.parameter_schema is EquipmentRiskInput
        assert "risk" in tool.tags

    def test_input_schema_valid(self):
        params = EquipmentRiskInput(equipment_code="EQ-001")
        assert params.equipment_code == "EQ-001"
        assert params.limit == 20  # default

    def test_input_schema_rejects_limit_too_high(self):
        with pytest.raises(Exception):
            EquipmentRiskInput(equipment_code="EQ-001", limit=101)

    def test_input_schema_rejects_limit_too_low(self):
        with pytest.raises(Exception):
            EquipmentRiskInput(equipment_code="EQ-001", limit=0)

    @pytest.mark.asyncio
    async def test_execute_with_mock_service(self):
        register_equipment_risk_tool()
        mock_graph = AsyncMock()
        mock_graph.find_equipment_risk.return_value = [
            {"equipment": "EQ-001", "defect_count": 15, "risk_score": 0.78},
        ]

        params = EquipmentRiskInput(equipment_code="EQ-001", limit=20)
        result = await equipment_risk_tool_func(
            params, user_id="u1", factory_id="lonhua", graph_service=mock_graph
        )

        mock_graph.find_equipment_risk.assert_called_once_with("EQ-001", 20)
        assert result[0]["equipment"] == "EQ-001"
        assert result[0]["risk_score"] == 0.78
