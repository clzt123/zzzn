"""Trace Application Service — transaction boundary + DTO assembly"""
from common.uow.base import UnitOfWork
from common.exceptions import BusinessException
from schemas.trace import BatchTraceRequest, TraceResponse
from orchestrators.trace_orchestrator.orchestrator import TraceOrchestrator
from orchestrators.trace_orchestrator.state import TraceState
from tools.registry import ToolExecutionContext


class TraceApplicationService:
    def __init__(self, uow_factory, orchestrator: TraceOrchestrator):
        self.uow_factory = uow_factory
        self.orchestrator = orchestrator

    async def trace(
        self, request: BatchTraceRequest,
        user_id: str, factory_id: str, roles: list[str]
    ) -> TraceResponse:
        context = ToolExecutionContext(
            user_id=user_id, factory_id=factory_id, user_roles=roles
        )
        initial_state: TraceState = {
            "batch_number": request.material_batch or request.work_order or request.defect_code or "",
            "max_depth": 5,
            "include_defects": True,
            "traced_nodes": [], "impacted_work_orders": [],
            "affected_products": [], "related_defects": [],
            "mes_work_orders": [], "material_info": {},
            "containment_scope": "", "impact_summary": "",
            "risk_score": 0.0, "recommended_actions": [],
            "error": None, "messages": [],
        }
        async with self.uow_factory(factory_id) as uow:
            result = await self.orchestrator.run(initial_state, context)
            await uow.commit()

        return TraceResponse(
            impacted_products=result.get("affected_products", []),
            impacted_customers=[],
            impacted_work_orders=result.get("impacted_work_orders", []),
            shipped_quantity=0,
            quarantine_recommendation=result.get("containment_scope", ""),
            trace_id=result.get("_metadata", {}).get("run_id", "unknown"),
        )
