"""Tests for Application Services — transaction boundary + DTO assembly"""
import pytest
from unittest.mock import MagicMock, AsyncMock

from schemas.rca import RCAAnalyzeRequest, RCAAnalyzeResponse, RootCause, SimilarCase, CAPARecommendation
from schemas.risk import RiskAlertItem, RiskDashboardResponse
from schemas.trace import BatchTraceRequest, TraceResponse
from schemas.report import ReportGenerateRequest, ReportResponse
from schemas.copilot import CopilotChatRequest, CopilotChatResponse
from apps.api.application.rca_app_service import RCAApplicationService
from apps.api.application.risk_app_service import RiskApplicationService
from apps.api.application.trace_app_service import TraceApplicationService
from apps.api.application.report_app_service import ReportApplicationService
from apps.api.application.copilot_app_service import CopilotApplicationService
from apps.api.dependencies import _NullUoW


def _uow_factory(fid):
    """Factory that returns a NullUoW instance directly (supports async context manager)."""
    return _NullUoW(fid)


SAMPLE_METADATA = {"_metadata": {"orchestrator": "test", "latency_ms": 10.0, "run_id": "test-run-123"}}


# ── RCA Application Service Tests ──────────────────────────────────────────

class TestRCAApplicationService:

    @pytest.mark.asyncio
    async def test_analyze_returns_response(self):
        """Test RCA analyze returns a properly structured RCAAnalyzeResponse."""
        mock_orchestrator = MagicMock()
        mock_orchestrator.run = AsyncMock(return_value={
            "root_causes": [{"cause": "Bridging", "evidence": "SPI image", "confidence": 0.95}],
            "confidence": 0.92,
            "similar_cases": [{"case_id": "C1", "defect_code": "D-032", "similarity": 0.88, "resolution": "Reflow", "source": "lonhua"}],
            "recommended_capa": [{"action": "Adjust stencil", "priority": "immediate", "responsible": "PQE"}],
            "risk_level": "medium",
            "requires_human_review": False,
            "citations": ["source-1"],
            **SAMPLE_METADATA,
        })

        service = RCAApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)
        request = RCAAnalyzeRequest(defect_code="D-032", symptom="Bridging on QFN pin 5")

        result = await service.analyze(request, user_id="u1", factory_id="lonhua", roles=["pqe"])

        assert isinstance(result, RCAAnalyzeResponse)
        assert len(result.root_causes) == 1
        assert result.root_causes[0].cause == "Bridging"
        assert result.confidence == 0.92
        assert len(result.similar_cases) == 1
        assert len(result.recommended_capa) == 1
        assert result.risk_level == "medium"
        assert result.requires_human_review is False
        assert result.analysis_id == "test-run-123"

    @pytest.mark.asyncio
    async def test_analyze_passes_correct_context(self):
        """Test that ToolExecutionContext receives correct user info."""
        mock_orchestrator = MagicMock()
        mock_orchestrator.run = AsyncMock(return_value={
            "root_causes": [], "confidence": 0.0, "similar_cases": [],
            "recommended_capa": [], "risk_level": "low",
            "requires_human_review": False, "citations": [],
            **SAMPLE_METADATA,
        })

        service = RCAApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)
        request = RCAAnalyzeRequest(defect_code="D-001", symptom="Testing symptom value")

        await service.analyze(request, user_id="user-42", factory_id="chengdu", roles=["sqe"])

        call_args = mock_orchestrator.run.call_args
        context = call_args[0][1]  # second positional arg is ToolExecutionContext
        assert context.user_id == "user-42"
        assert context.factory_id == "chengdu"
        assert context.user_roles == ["sqe"]

    @pytest.mark.asyncio
    async def test_analyze_handles_empty_result_gracefully(self):
        """Test that analyze handles an empty result dict from orchestrator."""
        mock_orchestrator = MagicMock()
        mock_orchestrator.run = AsyncMock(return_value={"_metadata": {"run_id": "empty-run"}})

        service = RCAApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)
        request = RCAAnalyzeRequest(defect_code="D-001", symptom="Valid symptom for test")

        result = await service.analyze(request, user_id="u1", factory_id="lonhua", roles=["pqe"])

        assert isinstance(result, RCAAnalyzeResponse)
        assert result.root_causes == []
        assert result.confidence == 0.0

    @pytest.mark.asyncio
    async def test_get_history_returns_placeholder(self):
        """Test get_history returns empty list structure."""
        mock_orchestrator = MagicMock()
        service = RCAApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)

        result = await service.get_history(user_id="u1", factory_id="lonhua")
        assert result == {"items": [], "total": 0}


# ── Risk Application Service Tests ─────────────────────────────────────────

class TestRiskApplicationService:

    @pytest.mark.asyncio
    async def test_assess_returns_response(self):
        """Test risk assess returns RiskDashboardResponse."""
        mock_orchestrator = MagicMock()
        mock_orchestrator.run = AsyncMock(return_value={
            "risk_level": "high",
            "risk_assessment": "CPK dropped to 0.9 on SMT-AOI-01",
            "cpk_value": 0.9,
            "spc_in_control": False,
            "probable_defects": ["bridging", "tombstone"],
            "preventive_actions": ["Reduce conveyor speed", "Inspect stencil"],
            "alerts": [{"alert_id": "a1", "alert_type": "cpk_alert", "risk_level": "high",
                        "affected_line": "SMT-AOI-01", "description": "CPK low",
                        "triggered_at": "2025-01-01T00:00:00", "acknowledged": False}],
            "defect_stats": [{"date": "2025-01-01", "count": 10}],
            **SAMPLE_METADATA,
        })

        service = RiskApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)

        result = await service.assess("SMT-AOI-01", 30, user_id="u1", factory_id="lonhua", roles=["pqe"])

        assert isinstance(result, RiskDashboardResponse)
        assert len(result.active_alerts) == 1
        assert result.active_alerts[0].risk_level == "high"
        assert result.risk_summary["risk_level"] == "high"

    @pytest.mark.asyncio
    async def test_assess_empty_alerts(self):
        """Test risk assess with no alerts."""
        mock_orchestrator = MagicMock()
        mock_orchestrator.run = AsyncMock(return_value={
            "risk_level": "low", "risk_assessment": "All normal",
            "cpk_value": None, "spc_in_control": True,
            "probable_defects": [], "preventive_actions": [],
            "alerts": [], "defect_stats": [],
            **SAMPLE_METADATA,
        })

        service = RiskApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)

        result = await service.assess("SMT-AOI-01", 7, user_id="u1", factory_id="lonhua", roles=["pqe"])
        assert result.active_alerts == []


# ── Trace Application Service Tests ────────────────────────────────────────

class TestTraceApplicationService:

    @pytest.mark.asyncio
    async def test_trace_returns_response(self):
        """Test batch trace returns TraceResponse."""
        mock_orchestrator = MagicMock()
        mock_orchestrator.run = AsyncMock(return_value={
            "affected_products": ["PROD-001", "PROD-002"],
            "impacted_work_orders": ["WO-123"],
            "containment_scope": "Quarantine batch. Inspect all affected products.",
            **SAMPLE_METADATA,
        })

        service = TraceApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)
        request = BatchTraceRequest(material_batch="BATCH-A")

        result = await service.trace(request, user_id="u1", factory_id="lonhua", roles=["pqe"])

        assert isinstance(result, TraceResponse)
        assert "PROD-001" in result.impacted_products
        assert "WO-123" in result.impacted_work_orders
        assert result.quarantine_recommendation != ""

    @pytest.mark.asyncio
    async def test_trace_with_work_order(self):
        """Test trace using work_order input."""
        mock_orchestrator = MagicMock()
        mock_orchestrator.run = AsyncMock(return_value={
            "affected_products": [], "impacted_work_orders": [],
            "containment_scope": "", **SAMPLE_METADATA,
        })

        service = TraceApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)
        request = BatchTraceRequest(work_order="WO-999")

        result = await service.trace(request, user_id="u1", factory_id="lonhua", roles=["sqe"])
        assert isinstance(result, TraceResponse)


# ── Report Application Service Tests ───────────────────────────────────────

class TestReportApplicationService:

    @pytest.mark.asyncio
    async def test_generate_returns_response(self):
        """Test report generate returns ReportResponse."""
        mock_orchestrator = MagicMock()
        mock_orchestrator.run = AsyncMock(return_value={
            "sections": [{"heading": "Problem Description", "content": "Bridging defect found."}],
            **SAMPLE_METADATA,
        })

        service = ReportApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)
        request = ReportGenerateRequest(anomaly_id="A-001", report_type="8d")

        result = await service.generate(request, user_id="u1", factory_id="lonhua", roles=["pqe"])

        assert isinstance(result, ReportResponse)
        assert result.report_type == "8d"
        assert "Problem Description" in result.markdown_content

    @pytest.mark.asyncio
    async def test_generate_empty_sections(self):
        """Test report generate with no sections."""
        mock_orchestrator = MagicMock()
        mock_orchestrator.run = AsyncMock(return_value={
            "sections": [], **SAMPLE_METADATA,
        })

        service = ReportApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)
        request = ReportGenerateRequest(anomaly_id="A-001", report_type="daily_brief")

        result = await service.generate(request, user_id="u1", factory_id="lonhua", roles=["pqe"])
        assert result.markdown_content == ""


# ── Copilot Application Service Tests ──────────────────────────────────────

class TestCopilotApplicationService:

    @pytest.mark.asyncio
    async def test_chat_returns_response(self):
        """Test copilot chat returns CopilotChatResponse."""
        mock_orchestrator = MagicMock()
        mock_orchestrator.run = AsyncMock(return_value={
            "response_message": "Hello! How can I help with your quality analysis?",
            "detected_intent": "general_qa",
            "citations": ["doc-1"],
            **SAMPLE_METADATA,
        })

        service = CopilotApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)
        request = CopilotChatRequest(message="Hello")

        result = await service.chat(request, user_id="u1", factory_id="lonhua", roles=["viewer"])

        assert isinstance(result, CopilotChatResponse)
        assert "Hello" in result.message
        assert result.intent == "general_qa"

    @pytest.mark.asyncio
    async def test_chat_with_conversation_id(self):
        """Test copilot chat preserves existing conversation_id."""
        mock_orchestrator = MagicMock()
        mock_orchestrator.run = AsyncMock(return_value={
            "response_message": "Continuing conversation.",
            "detected_intent": None,
            "citations": [],
            **SAMPLE_METADATA,
        })

        service = CopilotApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)
        request = CopilotChatRequest(message="Continue", conversation_id="conv-456")

        result = await service.chat(request, user_id="u1", factory_id="lonhua", roles=["viewer"])
        assert result.conversation_id == "conv-456"

    @pytest.mark.asyncio
    async def test_chat_stream_yields_versioned_events(self):
        """Test copilot chat_stream yields versioned SSE events.

        After Production Hardening, all SSE events are versioned:
        copilot.delta.v1, tool_call.v1, tool_result.v1, orchestrator.done.v1
        """
        # Create a fake chunk object with a .content attribute (simulates LangGraph AIMessageChunk)
        class FakeChunk:
            def __init__(self, content: str):
                self.content = content

        mock_orchestrator = MagicMock()
        async def mock_stream(*args, **kwargs):
            yield {"event": "on_chat_model_stream", "data": {"chunk": FakeChunk("Hello")}}
            yield {"event": "on_chat_model_stream", "data": {"chunk": FakeChunk(" World")}}
        mock_orchestrator.run_stream = mock_stream

        service = CopilotApplicationService(uow_factory=_uow_factory, orchestrator=mock_orchestrator)
        request = CopilotChatRequest(message="Hello")

        events = []
        async for event in service.chat_stream(request, user_id="u1", factory_id="lonhua", roles=["viewer"]):
            events.append(event)

        # 2 delta events + 1 terminal done event
        assert len(events) == 3
        assert events[0]["type"] == "copilot.delta.v1"
        assert events[0]["content"] == "Hello"
        assert events[1]["type"] == "copilot.delta.v1"
        assert events[1]["content"] == " World"
        assert events[2]["type"] == "orchestrator.done.v1"
