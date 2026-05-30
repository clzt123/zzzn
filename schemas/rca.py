"""schemas/rca.py — 根因分析 (Root Cause Analysis) 请求和响应模型 (v1.0.0)

本模块定义了 RCA (Root Cause Analysis) 功能链路的完整数据模型，包括:
    - RCAAnalyzeRequest: 分析请求输入，包含缺陷信息、工位、产线等上下文
    - RootCause: 单个根因分析结果，含原因、证据和置信度
    - SimilarCase: 历史相似案例匹配结果
    - CAPARecommendation: 纠正与预防措施 (CAPA) 建议
    - RCAAnalyzeResponse: 完整的分析响应，聚合以上所有结果

设计原则: Typed Schema First — 所有 AI 输出必须经过 Pydantic 验证和类型约束。
"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Literal


class RCAAnalyzeRequest(BaseModel):
    """根因分析请求模型。

    提交缺陷信息以触发AI自动根因分析。包含缺陷基础信息和可选的上下文筛选条件。

    属性:
        defect_code: 缺陷代码，必填，如 "FC-BR-001"。
        station: 工位名称，可选，如 "SMT-AOI-03"。
        production_line: 产线编号，可选。
        material_batch: 物料批次号，可选。
        equipment_id: 设备编号，可选。
        symptom: 缺陷症状描述，必填，长度5-2000字符。
        image_url: 缺陷图片URL，可选。

    验证规则:
        - symptom 长度必须在 5-2000 字符之间
        - defect_code 不能为空
    """
    defect_code: str = Field(..., description="Defect code, e.g. D-032")
    station: str | None = Field(None, description="Station, e.g. SMT-AOI-03")
    production_line: str | None = None
    material_batch: str | None = None
    equipment_id: str | None = None
    symptom: str = Field(..., min_length=5, max_length=2000)
    image_url: str | None = None


class RootCause(BaseModel):
    """根因模型。

    表示 AI 分析识别出的一个潜在根因，包含原因描述、支撑证据和置信度评估。

    属性:
        cause: 根因描述文本。
        evidence: 支撑该根因的证据说明。
        confidence: 置信度评分，取值范围 0.0-1.0，越接近 1.0 表示越确信。

    验证规则:
        - confidence 必须在 [0.0, 1.0] 范围内
    """
    cause: str
    evidence: str
    confidence: float = Field(ge=0.0, le=1.0)


class SimilarCase(BaseModel):
    """相似案例模型。

    表示从历史缺陷库中检索到的与当前缺陷相似的历史案例，
    用于辅助根因判断和提供参考解决方案。

    属性:
        case_id: 历史案例的唯一标识符。
        defect_code: 历史案例的缺陷代码。
        similarity: 与当前缺陷的相似度评分（通常在 0-1 之间）。
        resolution: 历史案例的解决方案描述。
        source: 案例数据来源，如 "defect_db"、"knowledge_base" 等。
    """
    case_id: str
    defect_code: str
    similarity: float
    resolution: str
    source: str


class CAPARecommendation(BaseModel):
    """纠正与预防措施 (CAPA) 建议模型。

    表示 AI 针对识别出的根因生成的纠正/预防措施建议，
    每条建议包含行动内容、优先级和责任人。

    属性:
        action: 具体行动描述，说明需要执行的操作。
        priority: 优先级，可选值为 "immediate"(立即)、"short_term"(短期)、"long_term"(长期)。
        responsible: 负责人/角色，默认值为 "PQE"(产品质量工程师)。

    验证规则:
        - priority 必须是 "immediate"、"short_term" 或 "long_term" 之一
    """
    action: str
    priority: Literal["immediate", "short_term", "long_term"]
    responsible: str = "PQE"


class RCAAnalyzeResponse(BaseModel):
    """根因分析完整响应模型。

    聚合 AI 根因分析的所有输出结果，包括根因列表、相似案例、
    CAPA 建议、风险评估和元数据信息。

    属性:
        root_causes: 识别出的根因列表（可能有多个潜在根因）。
        confidence: 整体分析置信度，取值范围 0.0-1.0。
        similar_cases: 匹配到的历史相似案例列表。
        recommended_capa: 推荐的纠正与预防措施列表。
        risk_level: 风险等级，可选值为 "high"、"medium"、"low"、"none"，默认 "low"。
        requires_human_review: 是否需要人工复核，默认 False。
        analysis_id: 本次分析的唯一标识符。
        model_used: 执行分析的 AI 模型名称。
        citations: 分析中引用的知识来源列表。
        generated_at: 分析生成时间，默认使用当前 UTC 时间。

    验证规则:
        - confidence 必须在 [0.0, 1.0] 范围内
        - risk_level 必须是预定义的四个等级之一
    """
    model_config = {"protected_namespaces": ()}
    root_causes: list[RootCause] = Field(default_factory=list)
    confidence: float = Field(ge=0.0, le=1.0)
    similar_cases: list[SimilarCase] = Field(default_factory=list)
    recommended_capa: list[CAPARecommendation] = Field(default_factory=list)
    risk_level: Literal["high", "medium", "low", "none"] = "low"
    requires_human_review: bool = False
    analysis_id: str
    model_used: str
    citations: list[str] = Field(default_factory=list)
    generated_at: datetime = Field(default_factory=datetime.utcnow)
