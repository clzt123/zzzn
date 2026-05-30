"""schemas/report.py — 质量报告生成数据模型 (v1.0.0)

本模块定义报告生成功能的 Pydantic 模型，支持多种质量报告格式:
    - 8D 报告 (8 Disciplines Problem Solving)
    - SCAR 报告 (Supplier Corrective Action Report)
    - MRB 报告 (Material Review Board)
    - Daily Brief 日报

模型包括:
    - ReportGenerateRequest: 报告生成请求
    - ReportResponse: 报告生成响应，包含多种格式的下载链接
"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field
from typing import Literal


class ReportGenerateRequest(BaseModel):
    """报告生成请求模型。

    用于提交生成质量报告的请求，指定异常ID和报告类型。

    属性:
        anomaly_id: 关联的异常记录ID。
        report_type: 报告类型，可选值为 "8d"(8D报告)、"scar"(供应商纠正措施报告)、
                     "mrb"(物料评审报告)、"daily_brief"(每日简报)。
        template_id: 报告模板ID，默认 "default"。

    验证规则:
        - report_type 必须为四种预定义类型之一
    """
    anomaly_id: str
    report_type: Literal["8d", "scar", "mrb", "daily_brief"]
    template_id: str = "default"


class ReportResponse(BaseModel):
    """报告生成响应模型。

    包含生成的质量报告的完整信息，提供多种格式的访问方式。

    属性:
        report_id: 生成的报告唯一标识符。
        report_type: 报告类型。
        markdown_content: 报告的 Markdown 文本内容。
        pdf_url: 报告的 PDF 文件下载链接，如果未生成则为 None。
        docx_url: 报告的 DOCX 文件下载链接，如果未生成则为 None。
        generated_at: 报告生成时间（ISO 格式字符串）。
    """
    report_id: str
    report_type: str
    markdown_content: str = ""
    pdf_url: str | None = None
    docx_url: str | None = None
    generated_at: str = ""
