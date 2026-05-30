"""编排器模块。

提供 Quality AI Copilot 的核心编排功能，所有编排器均继承自 BaseOrchestrator 基类，
通过 LangGraph 工作流实现各类质量分析任务的自动化执行。
"""

from orchestrators.base import BaseOrchestrator

__all__ = ["BaseOrchestrator"]
