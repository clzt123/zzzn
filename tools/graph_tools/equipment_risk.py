"""设备风险评估工具模块。

在图数据库中查找与特定设备关联的缺陷模式和历史风险记录，
评估设备相关的质量风险和维保需求。
"""

from pydantic import BaseModel, Field

from tools.base import ToolDefinition
from tools.registry import ToolRegistry
from domain.quality.enums import UserRole


class EquipmentRiskInput(BaseModel):
    """设备风险评估工具输入参数。

    Attributes:
        equipment_code: 要分析风险的设备代码。
        limit: 返回的缺陷记录数量上限（1-100）。
    """
    equipment_code: str = Field(
        ..., min_length=1, description="Equipment code to analyze risk for"
    )
    limit: int = Field(
        default=20, ge=1, le=100,
        description="Maximum number of defect records to return",
    )


async def equipment_risk_tool_func(
    params: EquipmentRiskInput,
    user_id: str,
    factory_id: str,
    *,
    graph_service=None,
) -> list[dict]:
    """查找与特定设备关联的缺陷模式和历史风险记录。

    Args:
        params: 设备风险评估输入参数。
        user_id: 用户 ID。
        factory_id: 工厂 ID。
        graph_service: 图服务（Phase 7 接线）。

    Returns:
        设备风险记录列表，或服务未接入时的占位结果。
    """
    if graph_service is not None:
        return await graph_service.find_equipment_risk(
            params.equipment_code, params.limit
        )

    return [{"status": "not_implemented", "message": "Service wiring in Phase 7"}]


def register_equipment_risk_tool() -> None:
    """向 ToolRegistry 注册设备风险评估工具。"""
    ToolRegistry.register(ToolDefinition(
        name="graph.equipment_risk",
        description="Find defect patterns and risk history linked to specific equipment to assess equipment-related quality risks and maintenance needs",
        category="graph",
        purity="readonly",
        func=equipment_risk_tool_func,
        required_roles=[
            UserRole.PQE,
            UserRole.SQE,
            UserRole.ADMIN,
            UserRole.QUALITY_SUPERVISOR,
        ],
        parameter_schema=EquipmentRiskInput,
        timeout_ms=15000,
        cache_enabled=True,
        cache_ttl=300,
        retry_policy=None,
        tags=["risk", "equipment", "graph"],
    ))
