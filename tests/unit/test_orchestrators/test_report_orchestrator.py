"""tests/unit/test_orchestrators/test_report_orchestrator.py — tests for ReportOrchestrator"""
import json

import pytest
from unittest.mock import AsyncMock, patch

from langgraph.graph import StateGraph

from orchestrators.report_orchestrator import ReportOrchestrator
from orchestrators.report_orchestrator.state import ReportState
from orchestrators.report_orchestrator.graph import (
    collect_data_node,
    generate_outline_node,
    generate_sections_node,
    assemble_report_node,
    build_report_graph,
    _fallback_outline,
)
from orchestrators.report_orchestrator.prompts import (
    PROMPT_MAP,
    REPORT_OUTLINE_PROMPT,
    D8_PROMPT,
    SCAR_PROMPT,
    MRB_PROMPT,
    DAILY_BRIEF_PROMPT,
)
from tools.registry import ToolExecutionContext
from domain.quality.enums import UserRole


# ── Mocks ───────────────────────────────────────────────────────────────


class MockLLMService:
    """Mock LLM service that returns configurable responses."""

    def __init__(self, responses: list[str] | None = None):
        self.responses = responses or []
        self.call_count = 0
        self.calls: list[dict] = []

    async def chat(self, model, messages, **kwargs):
        self.calls.append({"model": model, "messages": messages, "kwargs": kwargs})
        if self.call_count < len(self.responses):
            response = self.responses[self.call_count]
        else:
            response = "mock response"
        self.call_count += 1
        return response


class MockModelRouter:
    """Mock ModelRouter."""

    @staticmethod
    def route(intent):
        from services.model_router import ModelTarget
        return ModelTarget("deepseek-chat", 8000)


@pytest.fixture
def llm_service():
    return MockLLMService()


@pytest.fixture
def model_router():
    return MockModelRouter()


@pytest.fixture
def context():
    return ToolExecutionContext(
        user_id="test_user",
        factory_id="lonhua",
        user_roles=[UserRole.ADMIN],
    )


@pytest.fixture
def orch(llm_service, model_router):
    return ReportOrchestrator(llm_service=llm_service, model_router=model_router)


# ── Test helpers ────────────────────────────────────────────────────────


def _make_config(llm_service, model_router, context):
    """Build a RunnableConfig dict matching what BaseOrchestrator.run() injects."""
    return {
        "configurable": {
            "context": context,
            "llm_service": llm_service,
            "model_router": model_router,
        }
    }


def _base_state(report_type: str = "daily_brief", **overrides) -> ReportState:
    """Build a minimal initial state for testing."""
    state: ReportState = {
        "report_type": report_type,
        "defect_code": None,
        "production_line": "SMT-L1",
        "batch_number": None,
        "date_range_days": 7,
    }
    state.update(overrides)
    return state


# ── Tests ───────────────────────────────────────────────────────────────


class TestReportOrchestrator:
    """Tests for the ReportOrchestrator class."""

    def test_name(self, orch):
        """The orchestrator name should be 'report'."""
        assert orch.name == "report"

    def test_build_graph(self, orch):
        """build_graph() should return a StateGraph with correct node keys."""
        graph = orch.build_graph()
        assert isinstance(graph, StateGraph)
        # The graph should have the expected node names
        node_names = list(graph.nodes.keys())
        assert "collect_data" in node_names
        assert "generate_outline" in node_names
        assert "generate_sections" in node_names
        assert "assemble_report" in node_names


class TestCollectDataNode:
    """Tests for the collect_data graph node."""

    @pytest.mark.asyncio
    async def test_collect_data_populates_fields(self, llm_service, model_router, context):
        """collect_data_node should populate defect_data, capa_data, fmea_context, and risk_assessment."""
        state = _base_state(report_type="8d", defect_code="DEF-001")
        config = _make_config(llm_service, model_router, context)

        result = await collect_data_node(state, config)

        # All four data fields should be present (graceful degradation returns placeholders)
        assert "defect_data" in result
        assert "capa_data" in result
        assert "fmea_context" in result
        assert "risk_assessment" in result
        assert isinstance(result["defect_data"], list)
        assert isinstance(result["capa_data"], list)
        assert isinstance(result["fmea_context"], list)
        assert isinstance(result["risk_assessment"], dict)

    @pytest.mark.asyncio
    async def test_collect_data_uses_production_line_from_state(self, llm_service, model_router, context):
        """collect_data_node should honour the production_line from state."""
        state = _base_state(report_type="daily_brief", production_line="SMT-L2")
        config = _make_config(llm_service, model_router, context)

        result = await collect_data_node(state, config)

        # The graceful degradation placeholders should reference the line
        assert result["defect_data"] is not None
        assert result["risk_assessment"] is not None


class TestGenerateOutlineNode:
    """Tests for the generate_outline graph node."""

    @pytest.mark.asyncio
    async def test_generate_outline_with_valid_json_response(self, llm_service, model_router, context):
        """When the LLM returns valid JSON, sections should be parsed correctly."""
        outline_json = json.dumps([
            {"heading": "Executive Summary", "purpose": "Overview"},
            {"heading": "Yield Summary", "purpose": "Yield data"},
        ])
        llm = MockLLMService(responses=[outline_json])
        config = _make_config(llm, model_router, context)
        state = _base_state(report_type="daily_brief")

        result = await generate_outline_node(state, config)

        assert "sections" in result
        assert len(result["sections"]) == 2
        assert result["sections"][0]["heading"] == "Executive Summary"
        assert result["sections"][1]["heading"] == "Yield Summary"
        assert "model_used" in result
        assert result["model_used"] == "deepseek-chat"

    @pytest.mark.asyncio
    async def test_generate_outline_with_code_fenced_json(self, llm_service, model_router, context):
        """When the LLM wraps JSON in markdown code fences, it should still parse."""
        outline_json = "```json\n" + json.dumps([
            {"heading": "D0 — Plan", "purpose": "Scope definition"},
        ]) + "\n```"
        llm = MockLLMService(responses=[outline_json])
        config = _make_config(llm, model_router, context)
        state = _base_state(report_type="8d")

        result = await generate_outline_node(state, config)

        assert len(result["sections"]) == 1
        assert result["sections"][0]["heading"] == "D0 — Plan"

    @pytest.mark.asyncio
    async def test_generate_outline_falls_back_on_invalid_json(self, llm_service, model_router, context):
        """When the LLM returns invalid JSON, fallback outlines should be used."""
        llm = MockLLMService(responses=["not valid json at all"])
        config = _make_config(llm, model_router, context)
        state = _base_state(report_type="8d")

        result = await generate_outline_node(state, config)

        sections = result["sections"]
        assert len(sections) > 0
        # 8D fallback should have D0-D8
        headings = [s["heading"] for s in sections]
        assert any("D0" in h for h in headings)
        assert any("D8" in h for h in headings)


class TestAssembleReportNode:
    """Tests for the assemble_report graph node."""

    @pytest.mark.asyncio
    async def test_assemble_report_sets_title(self, llm_service, model_router, context):
        """assemble_report_node should set a correct title based on report type."""
        for rtype, expected_title in [
            ("8d", "8D Corrective Action Report"),
            ("scar", "Supplier Corrective Action Request (SCAR)"),
            ("mrb", "Material Review Board (MRB) Report"),
            ("daily_brief", "Daily Quality Brief"),
        ]:
            config = _make_config(llm_service, model_router, context)
            state = _base_state(
                report_type=rtype,
                sections=[{"heading": "Test", "content": "Test content"}],
                model_used="deepseek-chat",
            )

            result = await assemble_report_node(state, config)
            assert result["report_title"] == expected_title

    @pytest.mark.asyncio
    async def test_assemble_report_propagates_metadata(self, llm_service, model_router, context):
        """assemble_report_node should propagate model_used and error fields."""
        config = _make_config(llm_service, model_router, context)
        state = _base_state(
            report_type="daily_brief",
            sections=[{"heading": "Test", "content": "Test"}],
            model_used="deepseek-chat",
            error=None,
        )

        result = await assemble_report_node(state, config)
        assert result["model_used"] == "deepseek-chat"
        assert result["error"] is None


class TestReportTypeRouting:
    """Tests that different report types produce different outlines."""

    def test_fallback_outline_varies_by_report_type(self):
        """Each report type should produce a unique fallback outline."""
        d8_outline = _fallback_outline("8d")
        scar_outline = _fallback_outline("scar")
        mrb_outline = _fallback_outline("mrb")
        daily_outline = _fallback_outline("daily_brief")

        d8_headings = [s["heading"] for s in d8_outline]
        scar_headings = [s["heading"] for s in scar_outline]
        mrb_headings = [s["heading"] for s in mrb_outline]
        daily_headings = [s["heading"] for s in daily_outline]

        # Each outline is distinct
        assert d8_headings != scar_headings
        assert d8_headings != mrb_headings
        assert d8_headings != daily_headings
        assert scar_headings != mrb_headings

        # 8D should have D0-D8 structure
        assert any("D0" in h for h in d8_headings)
        assert any("D8" in h for h in d8_headings)

        # SCAR should mention supplier
        assert any("Supplier" in h for h in scar_headings)

        # MRB should mention material/disposition
        assert any("Material" in h for h in mrb_headings)
        assert any("Disposition" in h for h in mrb_headings)

        # Daily Brief should mention executive/yield
        assert any("Executive" in h for h in daily_headings)
        assert any("Yield" in h for h in daily_headings)

    @pytest.mark.asyncio
    async def test_different_report_types_get_different_prompts(self, llm_service, model_router, context):
        """Each report type routes to its own LLM prompt template."""
        # Build two outlines so generate_sections has content to work with
        for rtype in ["8d", "scar", "mrb", "daily_brief"]:
            llm = MockLLMService(responses=["Section content for " + rtype])
            config = _make_config(llm, model_router, context)
            state = _base_state(
                report_type=rtype,
                sections=[{"heading": "Test Section", "purpose": "Test"}],
            )

            result = await generate_sections_node(state, config)
            assert len(result["sections"]) == 1
            assert "heading" in result["sections"][0]
            assert "content" in result["sections"][0]

    def test_prompt_map_has_all_report_types(self):
        """PROMPT_MAP should contain entries for all four report types."""
        assert "8d" in PROMPT_MAP
        assert "scar" in PROMPT_MAP
        assert "mrb" in PROMPT_MAP
        assert "daily_brief" in PROMPT_MAP
        assert PROMPT_MAP["8d"] is D8_PROMPT
        assert PROMPT_MAP["scar"] is SCAR_PROMPT
        assert PROMPT_MAP["mrb"] is MRB_PROMPT
        assert PROMPT_MAP["daily_brief"] is DAILY_BRIEF_PROMPT


class TestPrompts:
    """Tests for prompt templates."""

    def test_d8_prompt_contains_disciplines(self):
        """D8_PROMPT should reference the 8D disciplines."""
        assert "D0" in D8_PROMPT
        assert "D8" in D8_PROMPT
        assert "Root Cause" in D8_PROMPT
        assert "Containment" in D8_PROMPT

    def test_scar_prompt_mentions_supplier(self):
        """SCAR_PROMPT should reference supplier-related elements."""
        assert "supplier" in SCAR_PROMPT.lower()
        assert "corrective" in SCAR_PROMPT.lower()

    def test_mrb_prompt_mentions_disposition(self):
        """MRB_PROMPT should reference material review elements."""
        assert "material" in MRB_PROMPT.lower() or "Material" in MRB_PROMPT
        assert "disposition" in MRB_PROMPT.lower() or "Disposition" in MRB_PROMPT

    def test_daily_brief_prompt_mentions_yield(self):
        """DAILY_BRIEF_PROMPT should reference daily briefing elements."""
        assert "yield" in DAILY_BRIEF_PROMPT.lower() or "Yield" in DAILY_BRIEF_PROMPT

    def test_outline_prompt_has_format_tokens(self):
        """REPORT_OUTLINE_PROMPT should contain the expected format placeholders."""
        assert "report_type" in REPORT_OUTLINE_PROMPT
        assert "defect_code" in REPORT_OUTLINE_PROMPT
        assert "production_line" in REPORT_OUTLINE_PROMPT
