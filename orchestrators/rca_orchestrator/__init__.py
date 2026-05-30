"""RCA（根因分析）编排器模块。

提供基于 5-Why 方法的根本原因分析功能，通过并行上下文检索（Graph + RAG + SQL + MES）
和深度推理，自动生成结构化的根因分析报告。
"""

from orchestrators.rca_orchestrator.orchestrator import RCAOrchestrator

__all__ = ["RCAOrchestrator"]
