"""schemas/report.py — report generation schemas (v1.0.0)"""
__version__ = "1.0.0"

from pydantic import BaseModel, Field
from typing import Literal


class ReportGenerateRequest(BaseModel):
    anomaly_id: str
    report_type: Literal["8d", "scar", "mrb", "daily_brief"]
    template_id: str = "default"


class ReportResponse(BaseModel):
    report_id: str
    report_type: str
    markdown_content: str = ""
    pdf_url: str | None = None
    docx_url: str | None = None
    generated_at: str = ""
