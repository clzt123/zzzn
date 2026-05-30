"""RAG 检索工具模块。

提供基于 RAG 的搜索工具：SOP 搜索、FMEA 搜索和通用质量问答。
这些工具通过向量检索从知识库中获取相关文档。
"""

from tools.rag_tools.sop_search import register_sop_search_tool
from tools.rag_tools.fmea_search import register_fmea_search_tool
from tools.rag_tools.quality_qa import register_quality_qa_tool


def register_rag_tools() -> None:
    """向 ToolRegistry 注册所有 RAG 工具。"""
    register_sop_search_tool()
    register_fmea_search_tool()
    register_quality_qa_tool()
