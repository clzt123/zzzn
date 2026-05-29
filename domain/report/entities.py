"""domain/report/entities.py"""
from dataclasses import dataclass
from domain.quality.enums import ReportType


@dataclass
class ReportRequest:
    report_type: ReportType
    source_id: str
    template_id: str = "default"
    output_format: str = "markdown"
