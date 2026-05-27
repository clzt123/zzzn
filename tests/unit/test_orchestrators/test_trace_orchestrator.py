"""tests/unit/test_orchestrators/test_trace_orchestrator.py — tests for TraceOrchestrator"""

import json
import pytest
from unittest.mock import AsyncMock, patch, MagicMock

from langchain_core.runnables import RunnableConfig
from langgraph.graph import StateGraph

from orchestrators.trace_orchestrator import (
    TraceOrchestrator,
    TraceState,
    build_trace_graph,
)
from orchestrators.trace_orchestrator.graph import (
    trace_graph_node,
    enrich_mes_node,
    analyze_impact_node,
    _extract_work_orders,
    _extract_products,
    _parse_llm_json,
)
from tools.registry import ToolExecutionContext
from domain.quality.enums import UserRole


# ---------------------------------------------------------------------------
# Mock services
# ---------------------------------------------------------------------------

class MockLLMService:
    """Async mock LLM service returning a controlled JSON analysis."""

    def __init__(self, response: str | None = None):
        self._response = response or json.dumps({
            "containment_scope": "factory",
            "impact_summary": "High-impact batch trace: 3 work orders affected across 2 lines.",
            "risk_score": 0.82,
            "recommended_actions": [
                "Quarantine WO-001, WO-002 immediately",
                "Notify SQE for supplier traceback",
                "Inspect all in-process units at Line SMT-L1",
            ],
        })
        self.calls: list[dict] = []

    async def chat(self, model: str, messages: list[dict], **kwargs) -> str:
        self.calls.append({"model": model, "messages": messages, "kwargs": kwargs})
        return self._response


class MockModelRouter:
    """Static model router returning a fixed target."""

    def route(self, intent: str):
        from services.model_router import ModelTarget
        return ModelTarget("deepseek-reasoner", 2000)


# ---------------------------------------------------------------------------
# Shared fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def llm_service() -> MockLLMService:
    return MockLLMService()


@pytest.fixture
def model_router() -> MockModelRouter:
    return MockModelRouter()


@pytest.fixture
def context() -> ToolExecutionContext:
    return ToolExecutionContext(
        user_id="test_user",
        factory_id="lonhua",
        user_roles=[UserRole.PQE, UserRole.ADMIN],
    )


@pytest.fixture
def config(llm_service, model_router, context) -> dict:
    return {
        "configurable": {
            "llm_service": llm_service,
            "model_router": model_router,
            "context": context,
        }
    }


@pytest.fixture
def trace_state() -> dict:
    return {
        "batch_number": "BATCH-2024-001",
        "max_depth": 3,
        "include_defects": True,
        "traced_nodes": [],
        "impacted_work_orders": [],
        "affected_products": [],
        "related_defects": [],
        "mes_work_orders": [],
        "material_info": {},
        "containment_scope": "",
        "impact_summary": "",
        "risk_score": 0.0,
        "recommended_actions": [],
        "error": None,
    }


@pytest.fixture
def sample_traced_nodes() -> list[dict]:
    return [
        {
            "batch_number": "BATCH-2024-001",
            "node_type": "MaterialBatch",
            "work_order": "WO-001",
            "product": "PCB-A-200",
            "records": [
                {"work_order": "WO-002", "product": "PCB-A-201"},
                {"work_order": "WO-003", "part_number": "PCB-B-100"},
            ],
        },
        {
            "batch_number": "BATCH-2024-001",
            "node_type": "ProductionOrder",
            "wo_number": "WO-004",
            "product_id": "PCB-C-300",
        },
    ]


# ---------------------------------------------------------------------------
# Test 1 — Orchestrator name
# ---------------------------------------------------------------------------

class TestTraceOrchestratorName:
    """Verify the orchestrator identifies itself correctly."""

    def test_name_returns_trace(self, llm_service, model_router):
        orch = TraceOrchestrator(llm_service=llm_service, model_router=model_router)
        assert orch.name == "trace"

    def test_name_is_string(self, llm_service, model_router):
        orch = TraceOrchestrator(llm_service=llm_service, model_router=model_router)
        assert isinstance(orch.name, str)
        assert len(orch.name) > 0


# ---------------------------------------------------------------------------
# Test 2 — build_graph returns StateGraph
# ---------------------------------------------------------------------------

class TestBuildGraph:
    """Verify the orchestrator constructs a valid LangGraph StateGraph."""

    def test_build_graph_returns_state_graph(self, llm_service, model_router):
        orch = TraceOrchestrator(llm_service=llm_service, model_router=model_router)
        graph = orch.build_graph()
        assert isinstance(graph, StateGraph)

    def test_build_trace_graph_function(self):
        graph = build_trace_graph()
        assert isinstance(graph, StateGraph)


# ---------------------------------------------------------------------------
# Test 3 — trace_graph_node with mock ToolRegistry
# ---------------------------------------------------------------------------

class TestTraceGraphNode:
    """Verify trace_graph_node calls graph.batch_trace and extracts data."""

    @pytest.mark.asyncio
    async def test_extracts_work_orders_and_products(
        self, config, sample_traced_nodes
    ):
        state: TraceState = {
            "batch_number": "BATCH-2024-001",
            "max_depth": 3,
            "include_defects": True,
        }

        graph_result = sample_traced_nodes
        defects_result = [
            {"defect_code": "BRIDGE-01", "count": 5},
        ]

        async def mock_execute(tool_name, params, ctx):
            if tool_name == "graph.batch_trace":
                return graph_result
            if tool_name == "graph.similar_defects":
                return defects_result
            raise RuntimeError(f"Unexpected tool: {tool_name}")

        with patch(
            "orchestrators.trace_orchestrator.graph.ToolRegistry.execute",
            side_effect=mock_execute,
        ):
            result = await trace_graph_node(state, config)

        assert "impacted_work_orders" in result
        assert len(result["impacted_work_orders"]) > 0
        assert "WO-001" in result["impacted_work_orders"]

        assert "affected_products" in result
        assert "PCB-A-200" in result["affected_products"]

        assert "related_defects" in result
        assert len(result["related_defects"]) == 1

        assert "traced_nodes" in result
        assert len(result["traced_nodes"]) == 2

    @pytest.mark.asyncio
    async def test_handles_tool_failure_gracefully(self, config):
        state: TraceState = {
            "batch_number": "BATCH-FAIL",
            "max_depth": 2,
            "include_defects": False,
        }

        async def mock_execute_raises(tool_name, params, ctx):
            raise RuntimeError("Graph DB unavailable")

        with patch(
            "orchestrators.trace_orchestrator.graph.ToolRegistry.execute",
            side_effect=mock_execute_raises,
        ):
            result = await trace_graph_node(state, config)

        assert result["traced_nodes"] == []
        assert result["impacted_work_orders"] == []
        assert result["affected_products"] == []
        assert result["error"] is not None
        assert "Graph DB unavailable" in result["error"]


# ---------------------------------------------------------------------------
# Test 4 — enrich_mes_node with mock MES responses
# ---------------------------------------------------------------------------

class TestEnrichMESNode:
    """Verify enrich_mes_node queries MES for work orders and material info."""

    @pytest.mark.asyncio
    async def test_enriches_work_orders_and_material(self, config):
        state: TraceState = {
            "batch_number": "BATCH-2024-001",
            "impacted_work_orders": ["WO-001", "WO-002"],
        }

        mes_wo_responses = {
            "WO-001": {"wo_number": "WO-001", "status": "In Progress", "quantity": 500},
            "WO-002": {"wo_number": "WO-002", "status": "Completed", "quantity": 300},
        }
        mes_batch_response = {
            "batch_number": "BATCH-2024-001",
            "supplier": "Foxconn Supplier Co.",
            "lot_number": "LOT-98765",
            "quantity": 5000,
            "inspection_status": "passed",
        }

        async def mock_execute(tool_name, params, ctx):
            if tool_name == "mes.work_order_query":
                wo = params.get("wo_number", "")
                return mes_wo_responses.get(wo, {"wo_number": wo, "status": "unknown"})
            if tool_name == "mes.material_batch_query":
                return mes_batch_response
            raise RuntimeError(f"Unexpected tool: {tool_name}")

        with patch(
            "orchestrators.trace_orchestrator.graph.ToolRegistry.execute",
            side_effect=mock_execute,
        ):
            result = await enrich_mes_node(state, config)

        assert "mes_work_orders" in result
        assert len(result["mes_work_orders"]) == 2
        assert result["mes_work_orders"][0]["wo_number"] == "WO-001"

        assert "material_info" in result
        assert result["material_info"]["supplier"] == "Foxconn Supplier Co."
        assert result["material_info"]["lot_number"] == "LOT-98765"

    @pytest.mark.asyncio
    async def test_handles_mes_partial_failure(self, config):
        state: TraceState = {
            "batch_number": "BATCH-FAIL",
            "impacted_work_orders": ["WO-001"],
        }

        async def mock_execute_partial(tool_name, params, ctx):
            if tool_name == "mes.work_order_query":
                raise RuntimeError("MES unavailable")
            if tool_name == "mes.material_batch_query":
                raise RuntimeError("MES unavailable")
            return {}

        with patch(
            "orchestrators.trace_orchestrator.graph.ToolRegistry.execute",
            side_effect=mock_execute_partial,
        ):
            result = await enrich_mes_node(state, config)

        # Should still produce work orders (with error entries)
        assert len(result["mes_work_orders"]) == 1
        assert result["mes_work_orders"][0]["status"] == "error"

        # Material info should also carry error
        assert result["material_info"].get("status") == "error"

    @pytest.mark.asyncio
    async def test_no_work_orders_no_mes_calls(self, config):
        """When there are no impacted work orders, no MES WO calls are made."""
        state: TraceState = {
            "batch_number": "BATCH-EMPTY",
            "impacted_work_orders": [],
        }

        call_count = 0

        async def mock_execute_count(tool_name, params, ctx):
            nonlocal call_count
            call_count += 1
            if tool_name == "mes.material_batch_query":
                return {"batch_number": "BATCH-EMPTY", "status": "not_found"}
            return {}

        with patch(
            "orchestrators.trace_orchestrator.graph.ToolRegistry.execute",
            side_effect=mock_execute_count,
        ):
            result = await enrich_mes_node(state, config)

        # Only material_batch_query called, no work_order_query calls
        assert len(result["mes_work_orders"]) == 0
        assert call_count == 1  # only material_batch_query


# ---------------------------------------------------------------------------
# Test 5 — analyze_impact_node with mock LLM
# ---------------------------------------------------------------------------

class TestAnalyzeImpactNode:
    """Verify analyze_impact_node uses LLM to produce structured analysis."""

    @pytest.mark.asyncio
    async def test_parses_llm_response_to_state(self, config):
        configurable = config["configurable"]
        # Ensure a clean mock LLM is used
        configurable["llm_service"] = MockLLMService()

        state: TraceState = {
            "batch_number": "BATCH-2024-001",
            "traced_nodes": [{"node": "test"}],
            "impacted_work_orders": ["WO-001"],
            "affected_products": ["PCB-A"],
            "related_defects": [],
            "mes_work_orders": [{"wo_number": "WO-001"}],
            "material_info": {"batch_number": "BATCH-2024-001"},
        }

        result = await analyze_impact_node(state, config)

        assert result["containment_scope"] == "factory"
        assert isinstance(result["risk_score"], float)
        assert 0.0 <= result["risk_score"] <= 1.0
        assert len(result["recommended_actions"]) == 3
        assert "Quarantine" in result["recommended_actions"][0]

    @pytest.mark.asyncio
    async def test_handles_llm_failure_gracefully(self, config):
        llm = MagicMock()
        llm.chat = AsyncMock(side_effect=RuntimeError("LLM timeout"))
        config["configurable"]["llm_service"] = llm

        state: TraceState = {
            "batch_number": "BATCH-ERR",
            "traced_nodes": [],
            "impacted_work_orders": [],
            "affected_products": [],
            "related_defects": [],
            "mes_work_orders": [],
            "material_info": {},
        }

        result = await analyze_impact_node(state, config)

        assert result["containment_scope"] == "unknown"
        assert "LLM timeout" in result["impact_summary"]
        assert result["risk_score"] == 0.5
        assert result["recommended_actions"] == []


# ---------------------------------------------------------------------------
# Test 6 — End-to-end run with mock services
# ---------------------------------------------------------------------------

class TestTraceOrchestratorRun:
    """Integration-style tests: full graph execution with mocked tools."""

    @pytest.fixture
    def orch(self, llm_service, model_router):
        orch = TraceOrchestrator(llm_service=llm_service, model_router=model_router)
        return orch

    @pytest.mark.asyncio
    async def test_run_returns_metadata(self, orch, context, llm_service):
        initial_state = {
            "batch_number": "BATCH-RUN-01",
            "max_depth": 2,
            "include_defects": False,
        }

        async def mock_execute(tool_name, params, ctx):
            if tool_name == "graph.batch_trace":
                return [{"batch_number": "BATCH-RUN-01", "work_order": "WO-R1"}]
            if tool_name == "mes.work_order_query":
                return {"wo_number": params.get("wo_number", ""), "status": "ok"}
            if tool_name == "mes.material_batch_query":
                return {"batch_number": "BATCH-RUN-01", "supplier": "Test"}
            return {}

        with patch(
            "orchestrators.trace_orchestrator.graph.ToolRegistry.execute",
            side_effect=mock_execute,
        ):
            result = await orch.run(initial_state, context)

        assert "_metadata" in result
        assert result["_metadata"]["orchestrator"] == "trace"
        assert isinstance(result["_metadata"]["latency_ms"], float)
        assert result["_metadata"]["latency_ms"] > 0
        assert isinstance(result["_metadata"]["run_id"], str)
        assert len(result["_metadata"]["run_id"]) > 0

    @pytest.mark.asyncio
    async def test_run_populates_work_orders(self, orch, context, llm_service):
        initial_state = {
            "batch_number": "BATCH-RUN-02",
            "max_depth": 2,
            "include_defects": False,
        }

        async def mock_execute(tool_name, params, ctx):
            if tool_name == "graph.batch_trace":
                return [
                    {"work_order": "WO-A", "product": "PCB-X"},
                    {"work_order": "WO-B", "product": "PCB-Y"},
                ]
            if tool_name == "mes.work_order_query":
                wo = params.get("wo_number", "")
                return {"wo_number": wo, "status": "active"}
            if tool_name == "mes.material_batch_query":
                return {"batch_number": "BATCH-RUN-02", "supplier": "TestCo"}
            return {}

        with patch(
            "orchestrators.trace_orchestrator.graph.ToolRegistry.execute",
            side_effect=mock_execute,
        ):
            result = await orch.run(initial_state, context)

        assert "impacted_work_orders" in result
        assert "WO-A" in result["impacted_work_orders"]
        assert "WO-B" in result["impacted_work_orders"]
        assert "affected_products" in result
        assert "PCB-X" in result["affected_products"]

    @pytest.mark.asyncio
    async def test_run_handles_graph_failure(self, orch, context, llm_service):
        initial_state = {
            "batch_number": "BATCH-FAIL-ALL",
            "max_depth": 2,
            "include_defects": False,
        }

        async def mock_execute_raises(tool_name, params, ctx):
            if tool_name == "graph.batch_trace":
                raise RuntimeError("Neo4j connection lost")
            return {}

        with patch(
            "orchestrators.trace_orchestrator.graph.ToolRegistry.execute",
            side_effect=mock_execute_raises,
        ):
            result = await orch.run(initial_state, context)

        assert result["error"] is not None
        assert "Neo4j" in result["error"]
        assert result["impacted_work_orders"] == []
        # Metadata should still be present even on errors
        assert "_metadata" in result

    @pytest.mark.asyncio
    async def test_reset_clears_state(self, orch, context, llm_service):
        """reset() should clear compiled graph and graph references."""
        initial_state = {"batch_number": "BATCH-RST", "max_depth": 1}

        async def mock_execute(tool_name, params, ctx):
            return []

        with patch(
            "orchestrators.trace_orchestrator.graph.ToolRegistry.execute",
            side_effect=mock_execute,
        ):
            await orch.run(initial_state, context)

        assert orch._compiled is not None
        orch.reset()
        assert orch._compiled is None
        assert orch.graph is None


# ---------------------------------------------------------------------------
# Test 7 — Helper functions
# ---------------------------------------------------------------------------

class TestHelpers:
    """Unit tests for graph helper functions."""

    def test_extract_work_orders_from_nodes(self, sample_traced_nodes):
        wos = _extract_work_orders(sample_traced_nodes)
        assert isinstance(wos, list)
        assert "WO-001" in wos
        assert "WO-002" in wos
        assert "WO-003" in wos
        assert "WO-004" in wos
        assert len(wos) == 4  # deduplicated

    def test_extract_work_orders_empty(self):
        assert _extract_work_orders([]) == []

    def test_extract_products_from_nodes(self, sample_traced_nodes):
        products = _extract_products(sample_traced_nodes)
        assert "PCB-A-200" in products
        assert "PCB-A-201" in products
        assert "PCB-B-100" in products
        assert "PCB-C-300" in products

    def test_extract_products_empty(self):
        assert _extract_products([]) == []

    def test_parse_llm_json_plain(self):
        raw = '{"containment_scope": "line", "risk_score": 0.3}'
        result = _parse_llm_json(raw)
        assert result["containment_scope"] == "line"
        assert result["risk_score"] == 0.3

    def test_parse_llm_json_with_markdown_fence(self):
        raw = """```json
{"containment_scope": "factory", "risk_score": 0.9}
```"""
        result = _parse_llm_json(raw)
        assert result["containment_scope"] == "factory"
        assert result["risk_score"] == 0.9

    def test_parse_llm_json_with_extra_whitespace(self):
        raw = '\n  \n{"risk_score": 0.75}  \n'
        result = _parse_llm_json(raw)
        assert result["risk_score"] == 0.75


# ---------------------------------------------------------------------------
# Test 8 — TraceState type
# ---------------------------------------------------------------------------

class TestTraceStateType:
    """Verify TraceState TypedDict fields."""

    def test_all_fields_defined(self):
        expected_keys = {
            "batch_number",
            "max_depth",
            "include_defects",
            "traced_nodes",
            "impacted_work_orders",
            "affected_products",
            "related_defects",
            "mes_work_orders",
            "material_info",
            "containment_scope",
            "impact_summary",
            "risk_score",
            "recommended_actions",
            "error",
            "messages",
        }
        # TypedDict.__annotations__ gives the field names
        assert set(TraceState.__annotations__) == expected_keys

    def test_creation_with_partial_state(self):
        """TraceState with total=False should accept partial assignment."""
        partial: TraceState = {"batch_number": "test", "max_depth": 2}
        assert partial["batch_number"] == "test"
        assert partial["max_depth"] == 2
