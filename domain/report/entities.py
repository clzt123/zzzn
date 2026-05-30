"""domain/report/entities.py — 报告生成领域实体。

本模块定义了报告生成相关的领域实体。
"""

from dataclasses import dataclass
from domain.quality.enums import ReportType


@dataclass
class ReportRequest:
    """报告生成请求实体。

    Attributes:
        report_type: 报告类型枚举（如 8d, scar, mrb, daily_brief）。
        source_id: 报告关联的数据源标识（如缺陷ID、工单ID等）。
        template_id: 使用的模板标识，默认为 "default"。
        output_format: 输出格式，默认为 "markdown"。
    """

    report_type: ReportType
    source_id: str
    template_id: str = "default"
    output_format: str = "markdown"
