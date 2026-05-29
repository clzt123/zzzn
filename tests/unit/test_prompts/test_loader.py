"""tests for prompts/loader.py"""
import pytest
from orchestrators.prompts.loader import load_prompt_set, get_prompt, list_prompt_sets, clear_cache


class TestPromptLoader:
    def teardown_method(self):
        clear_cache()

    def test_load_rca_prompts(self):
        prompts = load_prompt_set("rca", "1.0.0")
        assert "normalize" in prompts
        assert "reasoning" in prompts
        assert "synthesize" in prompts
        assert "{defect_code}" in prompts["normalize"]
        assert "{symptom}" in prompts["reasoning"]

    def test_load_risk_prompts(self):
        prompts = load_prompt_set("risk", "1.0.0")
        assert "risk_assessment" in prompts
        assert "alert_generation" in prompts
        assert "{production_line}" in prompts["risk_assessment"]

    def test_load_report_prompts(self):
        prompts = load_prompt_set("report", "1.0.0")
        assert "d8_report" in prompts
        assert "scar_report" in prompts
        assert "mrb_report" in prompts
        assert "daily_brief" in prompts
        assert "report_outline" in prompts

    def test_load_copilot_prompts(self):
        prompts = load_prompt_set("copilot", "1.0.0")
        assert "general_qa" in prompts
        assert "clarification" in prompts
        assert "response_format" in prompts

    def test_load_latest_version_without_specifying(self):
        prompts = load_prompt_set("rca")
        assert "normalize" in prompts

    def test_get_prompt_by_key(self):
        template = get_prompt("rca", "normalize", "1.0.0")
        assert "Defect Code" in template

    def test_get_prompt_key_not_found(self):
        with pytest.raises(KeyError):
            get_prompt("rca", "nonexistent_key", "1.0.0")

    def test_get_prompt_set_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_prompt_set("nonexistent_set")

    def test_list_prompt_sets(self):
        sets = list_prompt_sets()
        assert "rca" in sets
        assert "risk" in sets
        assert "report" in sets
        assert "copilot" in sets

    def test_cache_returns_same_object(self):
        prompts1 = load_prompt_set("rca", "1.0.0")
        prompts2 = load_prompt_set("rca", "1.0.0")
        assert prompts1 is prompts2

    def test_clear_cache_reloads(self):
        prompts1 = load_prompt_set("rca", "1.0.0")
        clear_cache()
        prompts2 = load_prompt_set("rca", "1.0.0")
        assert prompts1 is not prompts2
