"""schemas/trace.py — 物料批次追溯数据模型 (v1.0.0)

本模块定义质量追溯功能的 Pydantic 模型，用于追踪缺陷物料
对下游产品、客户和工单的影响范围，支持:
    - BatchTraceRequest: 按物料批次、工单或缺陷代码发起追溯
    - TraceResponse: 追溯结果，包含受影响的产品、客户和隔离建议
"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field


class BatchTraceRequest(BaseModel):
    """批次追溯请求模型。

    用于发起物料批次追溯查询。至少需要提供一个查询条件
    （物料批次、工单号或缺陷代码），支持组合查询。

    属性:
        material_batch: 物料批次编号，可选。
        work_order: 工单编号，可选。
        defect_code: 缺陷代码，可选。
    """
    material_batch: str | None = None
    work_order: str | None = None
    defect_code: str | None = None


class TraceResponse(BaseModel):
    """批次追溯响应模型。

    包含追溯查询的完整结果，列出受缺陷物料影响的产品、
    客户和工单，并提供隔离建议。

    属性:
        impacted_products: 受影响的产品代码列表。
        impacted_customers: 受影响的客户列表。
        impacted_work_orders: 受影响的工单编号列表。
        shipped_quantity: 已出货数量。
        quarantine_recommendation: 隔离建议文本，如 "立即隔离批次 XXX"。
        trace_id: 本次追溯的唯一标识符。
    """
    impacted_products: list[str] = Field(default_factory=list)
    impacted_customers: list[str] = Field(default_factory=list)
    impacted_work_orders: list[str] = Field(default_factory=list)
    shipped_quantity: int = 0
    quarantine_recommendation: str = ""
    trace_id: str = ""
