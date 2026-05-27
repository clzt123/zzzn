"""tests/unit/test_tools/test_rag_tools.py — Tests for RAG tools"""

import pytest
from unittest.mock import AsyncMock

from common.exceptions import PermissionException
from domain.quality.enums import UserRole
from tools.registry import ToolRegistry, ToolExecutionContext

from tools.rag_tools.sop_search import (
    SOPSearchInput,
    sop_search_tool_func,
    register_sop_search_tool,
)
from tools.rag_tools.fmea_search import (
    FMEASearchInput,
    fmea_search_tool_func,
    register_fmea_search_tool,
)
from tools.rag_tools.quality_qa import (
    QualityQAInput,
    quality_qa_tool_func,
    register_quality_qa_tool,
)


@pytest.fixture(autouse=True)
def _clear_registry():
    """Ensure a clean registry before every test."""
    ToolRegistry.clear()
    yield
    ToolRegistry.clear()


# ---------------------------------------------------------------------------
# SOP Search Tool Tests
# ---------------------------------------------------------------------------

class TestSOPSearchTool:
    def test_register_successful(self):
        register_sop_search_tool()
        tool = ToolRegistry.get("rag.sop_search")
        assert tool.name == "rag.sop_search"
        assert tool.category == "rag"
        assert tool.purity == "readonly"
        assert tool.cache_enabled is True
        assert tool.cache_ttl == 600
        assert UserRole.PQE in tool.required_roles
        assert UserRole.OPERATOR in tool.required_roles
        assert tool.parameter_schema is SOPSearchInput
        assert "sop" in tool.tags

    def test_input_schema_valid(self):
        params = SOPSearchInput(query="How to calibrate AOI machine")
        assert params.query == "How to calibrate AOI machine"
        assert params.top_k == 5  # default

    def test_input_schema_with_custom_top_k(self):
        params = SOPSearchInput(query="Soldering procedure for BGA", top_k=10)
        assert params.top_k == 10

    def test_input_schema_rejects_short_query(self):
        with pytest.raises(Exception):
            SOPSearchInput(query="ab")

    def test_input_schema_rejects_top_k_too_low(self):
        with pytest.raises(Exception):
            SOPSearchInput(query="valid query here", top_k=0)

    def test_input_schema_rejects_top_k_too_high(self):
        with pytest.raises(Exception):
            SOPSearchInput(query="valid query here", top_k=21)

    @pytest.mark.asyncio
    async def test_execute_with_mock_services(self):
        register_sop_search_tool()
        mock_embedding = AsyncMock()
        mock_embedding.encode_query.return_value = [0.1, 0.2, 0.3]
        mock_rag = AsyncMock()
        mock_rag.search_sop.return_value = [
            {"doc_id": "SOP-001", "title": "AOI Calibration", "score": 0.95},
            {"doc_id": "SOP-002", "title": "SPI Setup", "score": 0.82},
        ]

        params = SOPSearchInput(query="How to calibrate AOI machine", top_k=3)
        result = await sop_search_tool_func(
            params, user_id="u1", factory_id="lonhua",
            embedding_service=mock_embedding, rag_service=mock_rag,
        )

        mock_embedding.encode_query.assert_called_once_with("How to calibrate AOI machine")
        mock_rag.search_sop.assert_called_once_with([0.1, 0.2, 0.3], 3)
        assert len(result) == 2
        assert result[0]["doc_id"] == "SOP-001"

    @pytest.mark.asyncio
    async def test_execute_no_service_returns_placeholder(self):
        params = SOPSearchInput(query="valid query here")
        result = await sop_search_tool_func(
            params, user_id="u1", factory_id="lonhua"
        )
        assert result == [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]

    @pytest.mark.asyncio
    async def test_execute_permission_denied_for_viewer(self):
        register_sop_search_tool()
        context = ToolExecutionContext(
            user_id="viewer1",
            factory_id="lonhua",
            user_roles=[UserRole.VIEWER],
        )
        with pytest.raises(PermissionException) as exc_info:
            await ToolRegistry.execute("rag.sop_search", {"query": "valid query"}, context)
        assert exc_info.value.code == "TOOL_DENIED"


# ---------------------------------------------------------------------------
# FMEA Search Tool Tests
# ---------------------------------------------------------------------------

class TestFMEASearchTool:
    def test_register_successful(self):
        register_fmea_search_tool()
        tool = ToolRegistry.get("rag.fmea_search")
        assert tool.name == "rag.fmea_search"
        assert tool.category == "rag"
        assert tool.purity == "readonly"
        assert tool.cache_enabled is True
        assert UserRole.NPI_ENGINEER in tool.required_roles
        assert UserRole.ADMIN in tool.required_roles
        assert tool.parameter_schema is FMEASearchInput
        assert "fmea" in tool.tags

    def test_input_schema_valid(self):
        params = FMEASearchInput(query="Bridging failure mode cause analysis")
        assert params.query == "Bridging failure mode cause analysis"
        assert params.top_k == 5

    @pytest.mark.asyncio
    async def test_execute_with_mock_services(self):
        register_fmea_search_tool()
        mock_embedding = AsyncMock()
        mock_embedding.encode_query.return_value = [0.4, 0.5, 0.6]
        mock_rag = AsyncMock()
        mock_rag.search_fmea.return_value = [
            {"failure_mode": "Bridging", "rpn": 120, "detection": "AOI"},
        ]

        params = FMEASearchInput(query="Bridging causes", top_k=5)
        result = await fmea_search_tool_func(
            params, user_id="u1", factory_id="lonhua",
            embedding_service=mock_embedding, rag_service=mock_rag,
        )

        mock_embedding.encode_query.assert_called_once_with("Bridging causes")
        mock_rag.search_fmea.assert_called_once_with([0.4, 0.5, 0.6], 5)
        assert len(result) == 1
        assert result[0]["failure_mode"] == "Bridging"

    @pytest.mark.asyncio
    async def test_execute_permission_denied_for_operator(self):
        register_fmea_search_tool()
        context = ToolExecutionContext(
            user_id="operator1",
            factory_id="lonhua",
            user_roles=[UserRole.OPERATOR],
        )
        with pytest.raises(PermissionException):
            await ToolRegistry.execute("rag.fmea_search", {"query": "valid query here"}, context)


# ---------------------------------------------------------------------------
# Quality QA Tool Tests
# ---------------------------------------------------------------------------

class TestQualityQATool:
    def test_register_successful(self):
        register_quality_qa_tool()
        tool = ToolRegistry.get("rag.quality_qa")
        assert tool.name == "rag.quality_qa"
        assert tool.category == "rag"
        assert tool.purity == "readonly"
        # All roles should be included including VIEWER
        assert UserRole.VIEWER in tool.required_roles
        assert UserRole.OPERATOR in tool.required_roles
        assert tool.parameter_schema is QualityQAInput
        assert "qa" in tool.tags

    def test_input_schema_valid(self):
        params = QualityQAInput(query="What is the acceptable void percentage for BGA?")
        assert params.top_k == 5
        assert params.doc_types is None

    def test_input_schema_with_doc_types(self):
        params = QualityQAInput(
            query="void percentage standard",
            doc_types=["sop", "fmea", "quality_standard"],
        )
        assert params.doc_types == ["sop", "fmea", "quality_standard"]

    @pytest.mark.asyncio
    async def test_execute_with_mock_services(self):
        register_quality_qa_tool()
        mock_embedding = AsyncMock()
        mock_embedding.encode_query.return_value = [0.7, 0.8, 0.9]
        mock_rag = AsyncMock()
        mock_rag.search.return_value = [
            {"doc_id": "STD-001", "title": "IPC-610 Void Acceptability", "type": "quality_standard"},
        ]

        params = QualityQAInput(
            query="BGA void acceptance criteria",
            doc_types=["quality_standard"],
            top_k=3,
        )
        result = await quality_qa_tool_func(
            params, user_id="u1", factory_id="lonhua",
            embedding_service=mock_embedding, rag_service=mock_rag,
        )

        mock_embedding.encode_query.assert_called_once_with("BGA void acceptance criteria")
        mock_rag.search.assert_called_once_with([0.7, 0.8, 0.9], ["quality_standard"], 3)
        assert len(result) == 1
        assert result[0]["type"] == "quality_standard"

    @pytest.mark.asyncio
    async def test_execute_without_doc_types(self):
        register_quality_qa_tool()
        mock_embedding = AsyncMock()
        mock_embedding.encode_query.return_value = [0.1, 0.2, 0.3]
        mock_rag = AsyncMock()
        mock_rag.search.return_value = []

        params = QualityQAInput(query="reflow profile parameters", top_k=5)
        result = await quality_qa_tool_func(
            params, user_id="u1", factory_id="lonhua",
            embedding_service=mock_embedding, rag_service=mock_rag,
        )

        mock_rag.search.assert_called_once_with([0.1, 0.2, 0.3], None, 5)

    @pytest.mark.asyncio
    async def test_viewer_can_access_quality_qa(self):
        """VIEWER role should be able to use quality_qa tool."""
        register_quality_qa_tool()
        context = ToolExecutionContext(
            user_id="viewer1",
            factory_id="lonhua",
            user_roles=[UserRole.VIEWER],
        )
        # Should not raise PermissionException for viewer
        tool = ToolRegistry.get("rag.quality_qa")
        assert UserRole.VIEWER in tool.required_roles
