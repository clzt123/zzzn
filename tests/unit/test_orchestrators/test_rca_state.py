"""tests/unit/test_orchestrators/test_rca_state.py — tests for RCAState TypedDict"""
import pytest

from orchestrators.rca_orchestrator.state import RCAState


class TestRCAState:
    """Tests for RCAState TypedDict."""

    def test_instantiate_empty(self):
        """RCAState can be instantiated with no fields (total=False)."""
        state = RCAState()
        assert isinstance(state, dict)
        assert "defect_code" not in state

    def test_instantiate_partial_input_fields(self):
        """RCAState can be instantiated with only input fields."""
        state = RCAState(
            defect_code="D-032",
            symptom="solder bridge on QFP pin 12",
            station="SMT-AOI-03",
        )
        assert state["defect_code"] == "D-032"
        assert state["symptom"] == "solder bridge on QFP pin 12"
        assert state["station"] == "SMT-AOI-03"
        # Unspecified fields should not be present
        assert "material_batch" not in state
        assert "production_line" not in state

    def test_all_fields_are_accessible(self):
        """All declared RCAState fields can be set and read."""
        expected_fields = [
            "defect_code",
            "station",
            "production_line",
            "material_batch",
            "equipment_id",
            "symptom",
            "image_url",
            "normalized_defect",
            "graph_context",
            "rag_context",
            "sql_context",
            "mes_context",
            "reasoning_result",
            "root_causes",
            "confidence",
            "similar_cases",
            "recommended_capa",
            "risk_level",
            "citations",
            "requires_human_review",
            "error",
            "messages",
        ]

        # All fields are in the __annotations__
        for field in expected_fields:
            assert field in RCAState.__annotations__, f"Field '{field}' missing from RCAState annotations"

    def test_optional_image_url_is_none(self):
        """image_url can be set to None (optional field)."""
        state = RCAState(
            defect_code="D-001",
            symptom="cold joint on component U5",
        )
        # image_url not set, so should not be in state
        assert "image_url" not in state

    def test_normalized_defect_can_be_set(self):
        """normalized_defect dict can be set."""
        state = RCAState(
            normalized_defect={
                "standardized_type": "bridging",
                "confidence": 0.95,
                "reasoning": "Solder bridge description matches bridging pattern",
            }
        )
        assert state["normalized_defect"]["standardized_type"] == "bridging"
        assert state["normalized_defect"]["confidence"] == 0.95

    def test_context_lists_are_empty_by_default(self):
        """Context fields default to empty or absent."""
        state = RCAState()
        assert state.get("graph_context", []) == []
        assert state.get("rag_context", []) == []
        assert state.get("sql_context", []) == []
        assert state.get("mes_context", []) == []

    def test_error_field_can_be_none(self):
        """error field supports None for no-error state."""
        state = RCAState(error=None)
        assert state["error"] is None

    def test_messages_field_accepts_list(self):
        """messages field accepts a list (for langgraph add_messages)."""
        state = RCAState(messages=[{"role": "user", "content": "test"}])
        assert len(state["messages"]) == 1
        assert state["messages"][0]["role"] == "user"
