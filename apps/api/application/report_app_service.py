"""Report Application Service — transaction boundary + DTO assembly"""
from common.uow.base import UnitOfWork
from common.exceptions import BusinessException
from schemas.report import ReportGenerateRequest, ReportResponse
from orchestrators.report_orchestrator.orchestrator import ReportOrchestrator
from orchestrators.report_orchestrator.state import ReportState
from tools.registry import ToolExecutionContext


class ReportApplicationService:
    """报告生成应用服务，协调报告生成流程的事务边界与 DTO 组装。

    Attributes:
        uow_factory: 工作单元工厂函数。
        orchestrator: 报告编排器实例。
    """

    def __init__(self, uow_factory, orchestrator: ReportOrchestrator):
        """初始化报告应用服务。

        Args:
            uow_factory: 工作单元工厂函数，接收 factory_id 返回 UnitOfWork。
            orchestrator: ReportOrchestrator 编排器实例。
        """
        self.uow_factory = uow_factory
        self.orchestrator = orchestrator

    async def generate(
        self, request: ReportGenerateRequest,
        user_id: str, factory_id: str, roles: list[str]
    ) -> ReportResponse:
        """生成质量报告（8D、SCAR、MRB 或日报）。

        Args:
            request: 报告生成请求，包含报告类型和异常 ID。
            user_id: 当前用户 ID。
            factory_id: 当前工厂 ID。
            roles: 当前用户角色列表。

        Returns:
            ReportResponse: 生成的报告，包含 Markdown 内容和报告 ID。

        Raises:
            BusinessException: 业务逻辑异常时抛出。
        """
        context = ToolExecutionContext(
            user_id=user_id, factory_id=factory_id, user_roles=roles
        )
        initial_state: ReportState = {
            "report_type": request.report_type,
            "defect_code": request.anomaly_id,
            "production_line": None,
            "batch_number": None,
            "date_range_days": 30,
            "defect_data": [], "capa_data": [],
            "fmea_context": [], "risk_assessment": {},
            "report_title": "", "sections": [],
            "model_used": "deepseek-chat",
            "error": None, "messages": [],
        }
        async with self.uow_factory(factory_id) as uow:
            result = await self.orchestrator.run(initial_state, context)
            await uow.commit()

        sections_md = "\n\n".join(
            f"## {s['heading']}\n{s['content']}"
            for s in result.get("sections", [])
        )
        return ReportResponse(
            report_id=result.get("_metadata", {}).get("run_id", "unknown"),
            report_type=request.report_type,
            markdown_content=sections_md,
            pdf_url=None,
            docx_url=None,
            generated_at=result.get("_metadata", {}).get("run_id", ""),
        )
