"""tests/evaluation/test_vendors.py — vendor adapter + registry + runner tests"""
import pytest
from evaluation.vendors.models import (
    TokenUsageStats,
    VendorComparisonReport,
    VendorMetrics,
    VendorPricing,
)
from evaluation.vendors.registry import LLMVendorRegistry
from evaluation.vendors.adapters.deepseek import DeepSeekVendorAdapter
from evaluation.vendors.adapters.openai_adapter import OpenAIVendorAdapter
from evaluation.vendors.adapters.anthropic_adapter import AnthropicVendorAdapter
from evaluation.vendors.base import (
    BaseLLMVendorAdapter,
    VendorAdapterError,
    VendorCircuitBreakerOpenError,
    VendorTimeoutError,
)


# ── Models ───────────────────────────────────────────────────────

class TestTokenUsageStats:
    def test_default_stats(self):
        stats = TokenUsageStats()
        assert stats.prompt_tokens == 0
        assert stats.completion_tokens == 0
        assert stats.total_tokens == 0
        assert stats.cost_usd == 0.0

    def test_stats_with_usage(self):
        stats = TokenUsageStats(
            prompt_tokens=100, completion_tokens=200, total_tokens=300, cost_usd=0.05
        )
        assert stats.prompt_tokens == 100
        assert stats.total_tokens == 300
        assert stats.cost_usd == 0.05


class TestVendorMetrics:
    def test_default_metrics(self):
        m = VendorMetrics(vendor_name="deepseek", model_name="deepseek-chat")
        assert m.vendor_name == "deepseek"
        assert m.pass_rate == 0.0
        assert m.composite_score == 0.0

    def test_metrics_with_data(self):
        m = VendorMetrics(
            vendor_name="openai", model_name="gpt-4o",
            total_cases=20, pass_rate=0.9,
            hallucination_score=0.1, citation_score=0.8,
            calibration_ece=0.05, composite_score=0.85,
            latency_avg_ms=150.0, latency_p95_ms=300.0, latency_p99_ms=500.0,
        )
        assert m.pass_rate == 0.9
        assert m.latency_p99_ms == 500.0


class TestVendorPricing:
    def test_pricing_creation(self):
        p = VendorPricing(
            vendor_name="deepseek", model_name="deepseek-chat",
            input_cost_per_1m_tokens=0.14, output_cost_per_1m_tokens=0.28,
        )
        assert p.input_cost_per_1m_tokens == 0.14
        assert p.currency == "USD"


class TestVendorComparisonReport:
    def test_report_creation(self):
        report = VendorComparisonReport(report_id="VC-test")
        assert report.report_id == "VC-test"
        assert report.vendors_compared == []
        assert report.ranking == []

    def test_report_with_ranking(self):
        report = VendorComparisonReport(
            report_id="VC-test",
            vendors_compared=["deepseek", "openai"],
            ranking=["deepseek", "openai"],
        )
        assert report.ranking[0] == "deepseek"


# ── Registry ─────────────────────────────────────────────────────

class TestLLMVendorRegistry:
    def setup_method(self):
        self.registry = LLMVendorRegistry()

    def test_register_and_get(self):
        adapter = DeepSeekVendorAdapter()
        self.registry.register("deepseek", adapter)
        assert "deepseek" in self.registry
        assert self.registry.get("deepseek") is adapter

    def test_get_unknown_raises(self):
        with pytest.raises(KeyError):
            self.registry.get("unknown")

    def test_list_vendors(self):
        self.registry.register("a", DeepSeekVendorAdapter())
        self.registry.register("b", OpenAIVendorAdapter())
        vendors = self.registry.list_vendors()
        assert "a" in vendors
        assert "b" in vendors

    def test_unregister(self):
        self.registry.register("x", DeepSeekVendorAdapter())
        self.registry.unregister("x")
        assert "x" not in self.registry

    def test_clear(self):
        self.registry.register("a", DeepSeekVendorAdapter())
        self.registry.register("b", OpenAIVendorAdapter())
        self.registry.clear()
        assert len(self.registry) == 0

    def test_get_model_name(self):
        adapter = DeepSeekVendorAdapter(model_name="deepseek-reasoner")
        self.registry.register("deepseek", adapter)
        assert self.registry.get_model_name("deepseek") == "deepseek-reasoner"

    def test_len(self):
        self.registry.register("a", DeepSeekVendorAdapter())
        self.registry.register("b", OpenAIVendorAdapter())
        assert len(self.registry) == 2


# ── Adapters ─────────────────────────────────────────────────────

class TestDeepSeekAdapter:
    def setup_method(self):
        self.adapter = DeepSeekVendorAdapter()

    def test_vendor_identity(self):
        assert self.adapter.vendor_name == "deepseek"
        assert self.adapter.model_name == "deepseek-chat"

    def test_custom_model(self):
        adapter = DeepSeekVendorAdapter(model_name="deepseek-reasoner")
        assert adapter.model_name == "deepseek-reasoner"

    def test_pricing_info(self):
        pricing = self.adapter.get_pricing()
        assert pricing.vendor_name == "deepseek"
        assert pricing.input_cost_per_1m_tokens == 0.14
        assert pricing.output_cost_per_1m_tokens == 0.28

    def test_pricing_reasoner_model(self):
        adapter = DeepSeekVendorAdapter(model_name="deepseek-reasoner")
        pricing = adapter.get_pricing()
        assert pricing.input_cost_per_1m_tokens == 0.55

    def test_token_count_estimation(self):
        count = self.adapter.get_token_count("hello world")
        assert count > 0


class TestOpenAIAdapter:
    def setup_method(self):
        self.adapter = OpenAIVendorAdapter()

    def test_vendor_identity(self):
        assert self.adapter.vendor_name == "openai"
        assert self.adapter.model_name == "gpt-4o-mini"

    def test_custom_model(self):
        adapter = OpenAIVendorAdapter(model_name="gpt-4o")
        assert adapter.model_name == "gpt-4o"

    def test_pricing_info(self):
        pricing = self.adapter.get_pricing()
        assert pricing.vendor_name == "openai"
        assert pricing.input_cost_per_1m_tokens == 0.15

    def test_token_count_estimation(self):
        count = self.adapter.get_token_count("test message for token counting")
        assert count > 0


class TestAnthropicAdapter:
    def setup_method(self):
        self.adapter = AnthropicVendorAdapter()

    def test_vendor_identity(self):
        assert self.adapter.vendor_name == "anthropic"
        assert self.adapter.model_name == "claude-sonnet-4-6"

    def test_custom_model(self):
        adapter = AnthropicVendorAdapter(model_name="claude-opus-4-7")
        assert adapter.model_name == "claude-opus-4-7"

    def test_pricing_info(self):
        pricing = self.adapter.get_pricing()
        assert pricing.vendor_name == "anthropic"
        assert pricing.input_cost_per_1m_tokens == 3.00
        assert pricing.output_cost_per_1m_tokens == 15.00

    def test_token_count_estimation(self):
        count = self.adapter.get_token_count("hello world")
        assert count > 0


# ── Base Adapter Resilience ──────────────────────────────────────

class TestBaseAdapterResilience:
    def test_backoff_delay_increases(self):
        adapter = DeepSeekVendorAdapter()
        d1 = adapter._backoff_delay(1)
        d2 = adapter._backoff_delay(3)
        assert d2 > d1

    def test_backoff_delay_capped(self):
        adapter = DeepSeekVendorAdapter()
        d = adapter._backoff_delay(10)
        assert d <= 30.0

    def test_circuit_breaker_closed_initially(self):
        adapter = DeepSeekVendorAdapter()
        adapter._check_circuit_breaker("test")
        # Should not raise — circuit is closed

    def test_circuit_breaker_opens_after_threshold(self):
        adapter = DeepSeekVendorAdapter(circuit_breaker_threshold=2)
        adapter._on_failure()
        adapter._on_failure()
        with pytest.raises(VendorCircuitBreakerOpenError):
            adapter._check_circuit_breaker("test")

    def test_circuit_breaker_resets_on_success(self):
        adapter = DeepSeekVendorAdapter(circuit_breaker_threshold=2)
        adapter._on_failure()
        adapter._on_failure()
        adapter._on_success()
        # Should not raise — circuit reset on success
        adapter._check_circuit_breaker("test")

    def test_circuit_breaker_half_open_after_recovery(self):
        import time
        adapter = DeepSeekVendorAdapter(
            circuit_breaker_threshold=1, circuit_breaker_recovery_seconds=0.01
        )
        adapter._on_failure()
        with pytest.raises(VendorCircuitBreakerOpenError):
            adapter._check_circuit_breaker("test")
        time.sleep(0.02)
        # Should enter half-open and allow probe
        adapter._check_circuit_breaker("test")
