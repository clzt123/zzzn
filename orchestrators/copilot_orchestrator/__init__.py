"""orchestrators/copilot_orchestrator — CopilotOrchestrator package"""

from orchestrators.copilot_orchestrator.orchestrator import CopilotOrchestrator
from orchestrators.copilot_orchestrator.state import CopilotState
from orchestrators.copilot_orchestrator.intent_detector import detect_intent, DetectedIntent
from orchestrators.copilot_orchestrator.graph import build_copilot_graph

__all__ = [
    "CopilotOrchestrator",
    "CopilotState",
    "detect_intent",
    "DetectedIntent",
    "build_copilot_graph",
]
