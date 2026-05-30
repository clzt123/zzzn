"""Trace Application Service — transaction boundary + DTO assembly"""
from common.uow.base import UnitOfWork
from common.exceptions import BusinessException
from schemas.trace import BatchTraceRequest, TraceResponse
from orchestrators.trace_orchestrator.orchestrator import TraceOrchestrator
from orchestrators.trace_orchestrator.state import TraceState
from tools.registry import ToolExecutionContext


class TraceApplicationService:
    """批次追溯应用服务，协调物料批次追溯流程的事务边界与 DTO 组装。

    Attributes:
        uow_factory: 工作单元工厂函数。
        orchestrator: 追溯编排器实例。
    """

    def __init__(self, uow_factory, orchestrator: TraceOrchestrator):
        """初始化追溯应用服务。

        Args:
            uow_factory: 工作单元工厂函数，接收 factory_id 返回 UnitOfWork。
            orchestrator: TraceOrchestrator 编排器实例。
        """
        self.uow_factory = uow_factory
        self.orchestrator = orchestrator

    async def trace(
        self, request: BatchTraceRequest,
        user_id: str, factory_id: str, roles: list[str]
    ) -> TraceResponse:
        """对物料批次进行全链路追溯。

        Args:
            request: 追溯请求，包含物料批次、工单或缺陷编码。
            user_id: 当前用户 ID。
            factory_id: 当前工厂 ID。
            roles: 当前用户角色列表。

        Returns:
            TraceResponse: 追溯结果，包含受影响产品、工单和隔离建议。

        Raises:
            BusinessException: 业务逻辑异常时抛出。
        """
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
