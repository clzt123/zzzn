"""RCA Application Service — transaction boundary + DTO assembly"""
from common.uow.base import UnitOfWork
from common.exceptions import BusinessException
from schemas import rca as rca_schemas
from orchestrators.rca_orchestrator.orchestrator import RCAOrchestrator
from orchestrators.rca_orchestrator.state import RCAState
from tools.registry import ToolExecutionContext


class RCAApplicationService:
    """RCA（根因分析）应用服务，协调分析流程的事务边界与 DTO 组装。

    Attributes:
        uow_factory: 工作单元工厂函数。
        orchestrator: RCA 编排器实例。
    """

    def __init__(self, uow_factory, orchestrator: RCAOrchestrator):
        """初始化 RCA 应用服务。

        Args:
            uow_factory: 工作单元工厂函数，接收 factory_id 返回 UnitOfWork。
            orchestrator: RCAOrchestrator 编排器实例。
        """
        self.uow_factory = uow_factory
        self.orchestrator = orchestrator

    async def analyze(
        self, request: rca_schemas.RCAAnalyzeRequest,
        user_id: str, factory_id: str, roles: list[str]
    ) -> rca_schemas.RCAAnalyzeResponse:
        """执行缺陷根因分析。

        Args:
            request: 分析请求，包含缺陷编码、症状等信息。
            user_id: 当前用户 ID。
            factory_id: 当前工厂 ID。
            roles: 当前用户角色列表。

        Returns:
            RCAAnalyzeResponse: 分析结果，包含根因、置信度、相似案例和 CAPA 建议。

        Raises:
            BusinessException: 业务逻辑异常时抛出。
        """
        context = ToolExecutionContext(
            user_id=user_id, factory_id=factory_id, user_roles=roles
        )
        initial_state: RCAState = {
            "defect_code": request.defect_code,
            "station": request.station or "",
            "production_line": request.production_line or "",
            "material_batch": request.material_batch or "",
            "equipment_id": request.equipment_id or "",
            "symptom": request.symptom,
            "image_url": request.image_url,
            "normalized_defect": {},
            "graph_context": [], "rag_context": [], "sql_context": [], "mes_context": [],
            "reasoning_result": "",
            "root_causes": [], "confidence": 0.0,
            "similar_cases": [], "recommended_capa": [],
            "risk_level": "low", "citations": [],
            "requires_human_review": False,
            "messages": [], "error": None,
        }
        async with self.uow_factory(factory_id) as uow:
            result = await self.orchestrator.run(initial_state, context)
            await uow.commit()

        return rca_schemas.RCAAnalyzeResponse(
            root_causes=[rca_schemas.RootCause(**rc) for rc in result.get("root_causes", [])],
            confidence=result.get("confidence", 0.0),
            similar_cases=[rca_schemas.SimilarCase(**sc) for sc in result.get("similar_cases", [])],
            recommended_capa=[rca_schemas.CAPARecommendation(**rc) for rc in result.get("recommended_capa", [])],
            risk_level=result.get("risk_level", "low"),
            requires_human_review=result.get("requires_human_review", False),
            analysis_id=result.get("_metadata", {}).get("run_id", "unknown"),
            model_used="deepseek-reasoner",
            citations=result.get("citations", []),
        )

    async def get_history(self, user_id: str, factory_id: str) -> dict:
        """Placeholder for DB-backed analysis history."""
        async with self.uow_factory(factory_id) as uow:
            # In production, query analysis_history table via repository
            return {"items": [], "total": 0}
