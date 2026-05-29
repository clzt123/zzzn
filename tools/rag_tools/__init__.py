"""tools.rag_tools — RAG-based search tools for SOP, FMEA, and general quality Q&A"""

from tools.rag_tools.sop_search import register_sop_search_tool
from tools.rag_tools.fmea_search import register_fmea_search_tool
from tools.rag_tools.quality_qa import register_quality_qa_tool


def register_rag_tools() -> None:
    """Register all RAG tools with the ToolRegistry."""
    register_sop_search_tool()
    register_fmea_search_tool()
    register_quality_qa_tool()
