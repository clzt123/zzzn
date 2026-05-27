"""orchestrators/report_orchestrator/orchestrator.py — Report generation orchestrator"""
from orchestrators.base import BaseOrchestrator
from orchestrators.report_orchestrator.graph import build_report_graph


class ReportOrchestrator(BaseOrchestrator):
    """Orchestrator for automated quality report generation.

    Supports report types: 8d, scar, mrb, daily_brief.

    Workflow (4 nodes):
      1. collect_data    — parallel data collection from SQL, RAG, Alert tools
      2. generate_outline — LLM generates the report section structure
      3. generate_sections — LLM fills each section with content
      4. assemble_report — assembles final report with metadata
    """

    @property
    def name(self) -> str:
        return "report"

    def build_graph(self):
        return build_report_graph()
