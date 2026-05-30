"""Risk Application Service — transaction boundary + DTO assembly"""
from common.uow.base import UnitOfWork
from common.exceptions import BusinessException
from schemas import risk as risk_schemas
from orchestrators.risk_orchestrator.orchestrator import RiskOrchestrator
from orchestrators.risk_orchestrator.state import RiskState
from tools.registry import ToolExecutionContext


class RiskApplicationService:
    """风险评估应用服务，协调风险评估流程的事务边界与 DTO 组装。

    Attributes:
        uow_factory: 工作单元工厂函数。
        orchestrator: 风险编排器实例。
    """

    def __init__(self, uow_factory, orchestrator: RiskOrchestrator):
        """初始化风险评估应用服务。

        Args:
            uow_factory: 工作单元工厂函数，接收 factory_id 返回 UnitOfWork。
            orchestrator: RiskOrchestrator 编排器实例。
        """
        self.uow_factory = uow_factory
        self.orchestrator = orchestrator

    async def assess(
        self, production_line: str, time_window_days: int,
        user_id: str, factory_id: str, roles: list[str]
    ) -> risk_schemas.RiskDashboardResponse:
        """评估产线质量风险并生成仪表盘数据。

        Args:
            production_line: 产线标识。
            time_window_days: 时间窗口天数（1-365）。
            user_id: 当前用户 ID。
            factory_id: 当前工厂 ID。
            roles: 当前用户角色列表。

        Returns:
            RiskDashboardResponse: 风险仪表盘响应，包含活跃告警、风险摘要和 CPK 趋势。

        Raises:
            BusinessException: 业务逻辑异常时抛出。
        """
        context = ToolExecutionContext(
            user_id=user_id, factory_id=factory_id, user_roles=roles
        )
        initial_state: RiskState = {
            "production_line": production_line,
            "time_window_days": time_window_days,
            "factory_id": factory_id,
            "defect_stats": [], "equipment_history": [], "fmea_context": [],
            "risk_level": "low", "risk_assessment": "",
            "probable_defects": [], "affected_lines": [],
            "cpk_value": None, "spc_in_control": True,
            "alerts": [], "preventive_actions": [],
            "error": None, "messages": [],
        }
        async with self.uow_factory(factory_id) as uow:
            result = await self.orchestrator.run(initial_state, context)
            await uow.commit()

        alerts = [
            risk_schemas.RiskAlertItem(**a) for a in result.get("alerts", [])
        ]
        return risk_schemas.RiskDashboardResponse(
            active_alerts=alerts,
            risk_summary={
                "risk_level": result.get("risk_level", "low"),
                "assessment": result.get("risk_assessment", ""),
                "cpk_value": result.get("cpk_value"),
                "spc_in_control": result.get("spc_in_control", True),
                "probable_defects": result.get("probable_defects", []),
                "preventive_actions": result.get("preventive_actions", []),
            },
            cpk_trend=result.get("defect_stats", [])[:20],
        )
