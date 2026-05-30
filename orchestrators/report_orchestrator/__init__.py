"""报告生成编排器模块。

提供自动化的质量报告生成功能，支持 8D、SCAR、MRB 和每日简报等报告类型。
"""

from orchestrators.report_orchestrator.orchestrator import ReportOrchestrator

__all__ = ["ReportOrchestrator"]
