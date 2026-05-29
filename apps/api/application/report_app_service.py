"""Report Application Service — transaction boundary + DTO assembly"""
from common.uow.base import UnitOfWork
from common.exceptions import BusinessException
from schemas.report import ReportGenerateRequest, ReportResponse
from orchestrators.report_orchestrator.orchestrator import ReportOrchestrator
from orchestrators.report_orchestrator.state import ReportState
from tools.registry import ToolExecutionContext


class ReportApplicationService:
    def __init__(self, uow_factory, orchestrator: ReportOrchestrator):
        self.uow_factory = uow_factory
        self.orchestrator = orchestrator

    async def generate(
        self, request: ReportGenerateRequest,
        user_id: str, factory_id: str, roles: list[str]
    ) -> ReportResponse:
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
