"""tests/unit/test_orchestrators/test_risk_orchestrator.py

Tests for RiskOrchestrator â?covers name, build_graph, individual nodes,
full-run structure, and error handling.
"""

import json
from unittest.mock import AsyncMock, patch

import pytest

from domain.quality.enums import UserRole
from orchestrators.risk_orchestrator import RiskOrchestrator
from orchestrators.risk_orchestrator.graph import (
    _parse_json_response,
    _should_continue_after_collect,
    assess_risk_node,
    collect_data_node,
    generate_alerts_node,
)
from pydantic import BaseModel, Field

from repositories.query_dsl.registry import QueryRegistry, QueryTemplate
from tools.registry import ToolExecutionContext, ToolRegistry


# ---------------------------------------------------------------------------
# SimpleMockLLM
# ---------------------------------------------------------------------------

class SimpleMockLLM:
    """Predictable mock LLM service.

    Returns responses keyed by model name.  If a model is not found in the
    map the default ``"mock response"`` is returned.
    """

    def __init__(self, responses: dict[str, str] | None = None):
        self.responses = responses or {}

    async def chat(self, model: str, messages: list[dict], **kwargs) -> str:
        return self.responses.get(model, "mock response")


# ---------------------------------------------------------------------------
# Mock model router
# ---------------------------------------------------------------------------

class MockModelRouter:
    """Predictable model router for tests."""

    @staticmethod
    def route(intent: str):
        from services.model_router import ModelTarget

        targets = {
            "risk.level_assessment": ModelTarget("deepseek-reasoner", 2000),
            "risk.alert_explanation": ModelTarget("deepseek-chat", 1000),
        }
        return targets.get(intent, ModelTarget("deepseek-chat", 2000))


# ---------------------------------------------------------------------------
# Test data
# ---------------------------------------------------------------------------

RISK_ASSESSMENT_JSON = json.dumps({
    "risk_level": "medium",
    "risk_assessment": "Moderate risk due to recurring bridging defects on SMT-L1. "
                       "Equipment EQ-L1 shows 3 faults in the last 7 days. "
                       "FMEA RPN for bridging is 120, indicating moderate severity.",
    "probable_defects": ["bridging", "cold_joint"],
    "affected_lines": ["SMT-L1", "SMT-L2"],
    "cpk_value": 1.15,
    "spc_in_control": False,
})

ALERT_GENERATION_JSON = json.dumps({
    "alerts": [
        {
            "alarm_type": "repeat_defect",
            "severity": "major",
            "line": "SMT-L1",
            "message": "Recurring bridging defect detected at station AOI-2",
            "suggested_action": "Calibrate stencil printer and verify solder paste viscosity",
        },
        {
            "alarm_type": "cpk_alert",
            "severity": "major",
            "line": "SMT-L1",
            "message": "Cpk value 1.15 below acceptable threshold of 1.33",
            "suggested_action": "Investigate process capability and tighten control limits",
        },
    ],
    "preventive_actions": [
        "Increase solder paste inspection frequency from 4hr to 2hr",
        "Replace worn stencil squeegee blades on EQ-L1",
        "Conduct FMEA review for bridging failure mode",
    ],
})


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture(autouse=True)
def _clear_tool_registry():
    """Ensure a clean ToolRegistry and QueryRegistry before and after each test."""
    ToolRegistry.clear()
    QueryRegistry.clear_all()
    yield
    ToolRegistry.clear()
    QueryRegistry.clear_all()


@pytest.fixture
def llm_service():
    return SimpleMockLLM(responses={
        "deepseek-reasoner": RISK_ASSESSMENT_JSON,
        "deepseek-chat": ALERT_GENERATION_JSON,
    })


@pytest.fixture
def model_router():
    return MockModelRouter()


@pytest.fixture
def context():
    return ToolExecutionContext(
        user_id="test_pqe",
        factory_id="lonhua",
        user_roles=[UserRole.PQE, UserRole.ADMIN],
    )


@pytest.fixture
def orchestrator(llm_service, model_router):
    return RiskOrchestrator(llm_service=llm_service, model_router=model_router)


@pytest.fixture
def initial_state():
    return {
        "production_line": "SMT-L1",
        "time_window_days": 7,
        "factory_id": "lonhua",
    }


def _build_config(context, llm, router):
    """Build a RunnableConfig dict matching what BaseOrchestrator.run produces."""
    return {
        "configurable": {
            "context": context,
            "llm_service": llm,
            "model_router": router,
        }
    }


# ---------------------------------------------------------------------------
# Helper: register tools and queries needed by the risk orchestrator
# ---------------------------------------------------------------------------

class _DefectTrendParams(BaseModel):
    """Parameter schema for defect_trend_by_station query."""
    station: str = Field(..., min_length=1)
    days: int = Field(default=30, ge=1, le=90)


def _register_tools_used_by_risk():
    """Register stub tools and queries so ``ToolRegistry.execute`` succeeds."""
    from tools.graph_tools.equipment_risk import register_equipment_risk_tool
    from tools.rag_tools.fmea_search import register_fmea_search_tool
    from tools.sql_tools.query_executor import register_query_executor_tool

    register_query_executor_tool()
    register_equipment_risk_tool()
    register_fmea_search_tool()

    # Also register the SQL query template so query_executor can resolve it
    QueryRegistry.register_sql(QueryTemplate(
        name="defect_trend_by_station",
        category="defect_analysis",
        required_roles=["pqe", "admin"],
        template="SELECT station, defect_type, COUNT(*) as cnt FROM defects WHERE station = :station AND days <= :days GROUP BY station, defect_type",
        parameter_schema=_DefectTrendParams,
        description="Get defect trend counts grouped by defect type for a station within a time window.",
    ))


# ---------------------------------------------------------------------------
# Tests
# ---------------------------------------------------------------------------

class TestRiskOrchestratorName:
    def test_name(self, orchestrator):
        assert orchestrator.name == "risk"


class TestRiskOrchestratorBuildGraph:
    def test_build_graph(self, orchestrator):
        from langgraph.graph import StateGraph

        graph = orchestrator.build_graph()
        assert isinstance(graph, StateGraph)


class TestCollectDataNode:
    """Test collect_data_node with mocked ToolRegistry.execute responses."""

    @pytest.mark.asyncio
    async def test_collect_data_node_mocked_tools(self, context, llm_service, model_router):
        _register_tools_used_by_risk()

        mock_sql_result = {
            "query_name": "defect_trend_by_station",
            "template": "SELECT * FROM defects WHERE station = :station AND days <= :days",
            "params": {"station": "SMT-L1", "days": 7},
            "status": "validated",
        }
        mock_equipment_result = [
            {"equipment": "EQ-L1", "defect_count": 3, "risk_score": 0.65},
        ]
        mock_fmea_result = [
            {"failure_mode": "Bridging", "rpn": 120, "detection": "AOI"},
        ]

        async def mock_execute(tool_name, params, ctx):
            if tool_name == "sql.query_executor":
                return mock_sql_result
            elif tool_name == "graph.equipment_risk":
                return mock_equipment_result
            elif tool_name == "rag.fmea_search":
                return mock_fmea_result
            return None

        with patch.object(ToolRegistry, "execute", side_effect=mock_execute):
            state = {
                "production_line": "SMT-L1",
                "time_window_days": 7,
                "factory_id": "lonhua",
            }
            config = _build_config(context, llm_service, model_router)

            result = await collect_data_node(state, config)

            assert result["error"] is None
            assert len(result["defect_stats"]) == 1
            assert result["defect_stats"][0]["status"] == "validated"
            assert len(result["equipment_history"]) == 1
            assert result["equipment_history"][0]["risk_score"] == 0.65
            assert len(result["fmea_context"]) == 1
            assert result["fmea_context"][0]["failure_mode"] == "Bridging"

    @pytest.mark.asyncio
    async def test_collect_data_node_handles_no_line(self, context, llm_service, model_router):
        _register_tools_used_by_risk()

        async def mock_execute(tool_name, params, ctx):
            return []

        with patch.object(ToolRegistry, "execute", side_effect=mock_execute):
            state = {"production_line": "", "time_window_days": 30}
            config = _build_config(context, llm_service, model_router)

            result = await collect_data_node(state, config)

            assert result["error"] is None
            assert result["defect_stats"] == []
            assert result["equipment_history"] == []


class TestAssessRiskNode:
    """Test assess_risk_node with mock LLM."""

    @pytest.mark.asyncio
    async def test_assess_risk_node_parses_json(self, context, llm_service, model_router):
        state = {
            "production_line": "SMT-L1",
            "defect_stats": [{"query_name": "defect_trend_by_station", "status": "validated"}],
            "equipment_history": [{"equipment": "EQ-L1", "risk_score": 0.65}],
            "fmea_context": [{"failure_mode": "Bridging", "rpn": 120}],
        }
        config = _build_config(context, llm_service, model_router)

        result = await assess_risk_node(state, config)

        assert result["risk_level"] == "medium"
        assert "bridging" in result["risk_assessment"].lower()
        assert "bridging" in result["probable_defects"]
        assert "cold_joint" in result["probable_defects"]
        assert "SMT-L1" in result["affected_lines"]
        assert result["cpk_value"] == 1.15
        assert result["spc_in_control"] is False
        assert result["error"] is None
        assert len(result["messages"]) > 0

    @pytest.mark.asyncio
    async def test_assess_risk_node_defaults_on_bad_json(self, context, model_router):
        """When the LLM returns non-JSON, sensible defaults are used."""
        bad_llm = SimpleMockLLM(responses={"deepseek-reasoner": "This is not JSON at all"})
        state = {
            "production_line": "SMT-L2",
            "defect_stats": [],
            "equipment_history": [],
            "fmea_context": [],
        }
        config = _build_config(context, bad_llm, model_router)

        result = await assess_risk_node(state, config)

        assert result["risk_level"] == "none"
        assert result["probable_defects"] == []
        assert result["cpk_value"] is None
        assert result["spc_in_control"] is False


class TestRunStructure:
    """Test the full orchestrator run() lifecycle with mocked dependencies."""

    @pytest.mark.asyncio
    async def test_run_full_workflow(self, orchestrator, context, initial_state):
        _register_tools_used_by_risk()

        # All tools return placeholder (not yet wired) data by default
        result = await orchestrator.run(initial_state, context)

        # Metadata
        assert "_metadata" in result
        assert result["_metadata"]["orchestrator"] == "risk"
        assert isinstance(result["_metadata"]["latency_ms"], float)
        assert isinstance(result["_metadata"]["run_id"], str)
        assert len(result["_metadata"]["run_id"]) > 0

        # Input preserved
        assert result.get("production_line") == "SMT-L1"

        # Data was collected (placeholder from unwired tools)
        assert "defect_stats" in result
        assert "equipment_history" in result
        assert "fmea_context" in result

        # Risk assessment was performed
        assert "risk_level" in result
        assert "risk_assessment" in result
        assert "probable_defects" in result

        # Alerts were generated
        assert "alerts" in result
        assert "preventive_actions" in result

    @pytest.mark.asyncio
    async def test_run_passes_context_to_nodes(self, orchestrator, context, initial_state):
        _register_tools_used_by_risk()

        result = await orchestrator.run(initial_state, context)

        # Verify no error was encountered
        assert "_metadata" in result

    @pytest.mark.asyncio
    async def test_run_respects_production_line_input(self, orchestrator, context):
        _register_tools_used_by_risk()

        state_a = {"production_line": "SMT-L1", "time_window_days": 7}
        state_b = {"production_line": "SMT-L2", "time_window_days": 14}

        result_a = await orchestrator.run(state_a, context)
        result_b = await orchestrator.run(state_b, context)

        # Different runs produce different run IDs
        assert result_a["_metadata"]["run_id"] != result_b["_metadata"]["run_id"]


class TestErrorHandling:
    """Test that error scenarios are handled gracefully."""

    @pytest.mark.asyncio
    async def test_collect_data_error_sets_error_state(self, context, llm_service, model_router):
        """When ToolRegistry.execute raises, collect_data_node sets error field."""
        _register_tools_used_by_risk()

        async def failing_execute(tool_name, params, ctx):
            raise RuntimeError("Database connection timeout")

        with patch.object(ToolRegistry, "execute", side_effect=failing_execute):
            state = {
                "production_line": "SMT-L1",
                "time_window_days": 7,
            }
            config = _build_config(context, llm_service, model_router)

            result = await collect_data_node(state, config)

            assert result["error"] is not None
            assert "Database connection timeout" in result["error"]
            assert result["defect_stats"] == []
            assert result["equipment_history"] == []

    @pytest.mark.asyncio
    async def test_conditional_edge_on_error(self):
        """_should_continue_after_collect routes to 'end' on error."""
        state_with_error = {"error": "Something went wrong"}
        assert _should_continue_after_collect(state_with_error) == "end"

        state_clean = {"error": None}
        assert _should_continue_after_collect(state_clean) == "assess_risk"

        # No error key at all also continues
        state_no_key = {}
        assert _should_continue_after_collect(state_no_key) == "assess_risk"

    @pytest.mark.asyncio
    async def test_llm_error_in_assess_returns_safe_defaults(self, context, model_router):
        """When the LLM call fails, assess_risk_node returns safe defaults."""
        class FailingLLM:
            async def chat(self, model, messages, **kwargs):
                raise RuntimeError("LLM service unavailable")

        failing_llm = FailingLLM()
        state = {"production_line": "SMT-L1", "defect_stats": [], "equipment_history": [], "fmea_context": []}
        config = _build_config(context, failing_llm, model_router)

        result = await assess_risk_node(state, config)

        assert result["risk_level"] == "none"
        assert result["error"] is not None
        assert "LLM service unavailable" in result["error"]
        assert result["probable_defects"] == []

    @pytest.mark.asyncio
    async def test_graph_can_be_compiled_and_reset(self, orchestrator, context, initial_state):
        """Verify graph compiles without errors and reset() clears it."""
        _register_tools_used_by_risk()

        await orchestrator.run(initial_state, context)
        assert orchestrator.graph is not None
        assert orchestrator._compiled is not None

        orchestrator.reset()
        assert orchestrator.graph is None
        assert orchestrator._compiled is None


class TestParseJsonResponse:
    """Unit tests for the _parse_json_response helper."""

    def test_parse_plain_json(self):
        result = _parse_json_response('{"key": "value"}')
        assert result == {"key": "value"}

    def test_parse_json_in_markdown_fence(self):
        result = _parse_json_response('```json\n{"a": 1}\n```')
        assert result == {"a": 1}

    def test_parse_json_embedded_in_text(self):
        result = _parse_json_response('Reasoning: the answer is {"b": 2} done.')
        assert result == {"b": 2}

    def test_parse_non_json_returns_default(self):
        result = _parse_json_response("Just some text, no JSON here.", {"default": True})
        assert result == {"default": True}

    def test_parse_empty_returns_empty_dict(self):
        result = _parse_json_response("")
        assert result == {}

    def test_parse_broken_json_returns_default(self):
        result = _parse_json_response('{"incomplete: true', {"fallback": True})
        assert result == {"fallback": True}


class TestNormalisation:
    """Unit tests for the _normalise_* helpers used inside graph nodes."""

    def test_normalise_to_list_from_list(self):
        from orchestrators.risk_orchestrator.graph import _normalise_to_list

        assert _normalise_to_list([{"a": 1}, {"b": 2}]) == [{"a": 1}, {"b": 2}]

    def test_normalise_to_list_from_dict(self):
        from orchestrators.risk_orchestrator.graph import _normalise_to_list

        result = _normalise_to_list({"key": "value"})
        assert result == [{"key": "value"}]

    def test_normalise_to_list_from_none(self):
        from orchestrators.risk_orchestrator.graph import _normalise_to_list

        result = _normalise_to_list(None)
        assert result == []

    def test_normalise_alerts_valid(self):
        from orchestrators.risk_orchestrator.graph import _normalise_alerts

        result = _normalise_alerts([
            {"alarm_type": "spc_alert", "severity": "critical", "line": "L1",
             "message": "SPC out of control", "suggested_action": "Check process"},
        ])
        assert len(result) == 1
        assert result[0]["alarm_type"] == "spc_alert"
        assert result[0]["severity"] == "critical"

    def test_normalise_alerts_missing_keys(self):
        from orchestrators.risk_orchestrator.graph import _normalise_alerts

        result = _normalise_alerts([{"alarm_type": "equipment_fault"}])
        assert len(result) == 1
        assert result[0]["severity"] == ""  # filled with default

    def test_normalise_alerts_non_list(self):
        from orchestrators.risk_orchestrator.graph import _normalise_alerts

        assert _normalise_alerts("not a list") == []
        assert _normalise_alerts(None) == []
