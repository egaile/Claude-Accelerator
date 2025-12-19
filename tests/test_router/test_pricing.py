"""Tests for pricing module."""

import pytest

from src.core.models import ModelTier, CostEstimate, CLAUDE_MODELS, MODEL_PRICING
from src.core.router.pricing import (
    estimate_cost,
    compare_model_costs,
    calculate_savings,
    project_monthly_cost,
    get_cost_optimization_recommendations,
    format_cost,
)


class TestModelPricing:
    """Tests for MODEL_PRICING constants."""

    def test_all_models_have_pricing(self):
        """Test that all model tiers have pricing defined."""
        for tier in ModelTier:
            model = CLAUDE_MODELS[tier]
            assert model in MODEL_PRICING
            pricing = MODEL_PRICING[model]
            assert "input_per_1k" in pricing
            assert "output_per_1k" in pricing

    def test_pricing_order(self):
        """Test that Haiku < Sonnet < Opus pricing."""
        haiku = CLAUDE_MODELS[ModelTier.HAIKU]
        sonnet = CLAUDE_MODELS[ModelTier.SONNET]
        opus = CLAUDE_MODELS[ModelTier.OPUS]

        haiku_input = MODEL_PRICING[haiku]["input_per_1k"]
        sonnet_input = MODEL_PRICING[sonnet]["input_per_1k"]
        opus_input = MODEL_PRICING[opus]["input_per_1k"]

        assert haiku_input < sonnet_input < opus_input

    def test_latency_estimates_exist(self):
        """Test that latency estimates are provided."""
        for tier in ModelTier:
            model = CLAUDE_MODELS[tier]
            pricing = MODEL_PRICING[model]
            assert "avg_latency_ms" in pricing


class TestEstimateCost:
    """Tests for estimate_cost function."""

    def test_estimate_cost_basic(self):
        """Test basic cost estimation."""
        model = CLAUDE_MODELS[ModelTier.HAIKU]
        estimate = estimate_cost(model, input_tokens=1000, output_tokens=500)

        assert isinstance(estimate, CostEstimate)
        assert estimate.input_cost > 0
        assert estimate.output_cost > 0
        assert estimate.total_cost == estimate.input_cost + estimate.output_cost

    def test_estimate_cost_zero_tokens(self):
        """Test cost estimation with zero tokens."""
        model = CLAUDE_MODELS[ModelTier.HAIKU]
        estimate = estimate_cost(model, input_tokens=0, output_tokens=0)

        assert estimate.total_cost == 0

    def test_estimate_includes_currency(self):
        """Test that estimate includes currency."""
        model = CLAUDE_MODELS[ModelTier.SONNET]
        estimate = estimate_cost(model, input_tokens=100, output_tokens=100)

        assert estimate.currency == "USD"

    def test_haiku_cheaper_than_sonnet(self):
        """Test that Haiku is cheaper than Sonnet for same tokens."""
        haiku = CLAUDE_MODELS[ModelTier.HAIKU]
        sonnet = CLAUDE_MODELS[ModelTier.SONNET]

        haiku_cost = estimate_cost(haiku, 1000, 1000)
        sonnet_cost = estimate_cost(sonnet, 1000, 1000)

        assert haiku_cost.total_cost < sonnet_cost.total_cost

    def test_sonnet_cheaper_than_opus(self):
        """Test that Sonnet is cheaper than Opus for same tokens."""
        sonnet = CLAUDE_MODELS[ModelTier.SONNET]
        opus = CLAUDE_MODELS[ModelTier.OPUS]

        sonnet_cost = estimate_cost(sonnet, 1000, 1000)
        opus_cost = estimate_cost(opus, 1000, 1000)

        assert sonnet_cost.total_cost < opus_cost.total_cost


class TestCompareModelCosts:
    """Tests for compare_model_costs function."""

    def test_comparison_all_models(self):
        """Test that comparison includes all models."""
        comparison = compare_model_costs(input_tokens=1000, output_tokens=500)

        for tier in ModelTier:
            model = CLAUDE_MODELS[tier]
            assert model in comparison

    def test_comparison_values_are_estimates(self):
        """Test that comparison values are CostEstimate objects."""
        comparison = compare_model_costs(input_tokens=1000, output_tokens=500)

        for model, estimate in comparison.items():
            assert isinstance(estimate, CostEstimate)


class TestCalculateSavings:
    """Tests for calculate_savings function."""

    def test_savings_haiku_vs_opus(self):
        """Test savings calculation between Haiku and Opus."""
        haiku = CLAUDE_MODELS[ModelTier.HAIKU]
        opus = CLAUDE_MODELS[ModelTier.OPUS]

        savings = calculate_savings(
            actual_model=haiku,
            alternative_model=opus,
            input_tokens=1000,
            output_tokens=500,
        )

        # Haiku should save money vs Opus
        assert savings["savings_absolute"] > 0
        assert savings["savings_percentage"] > 0


class TestProjectMonthlyCost:
    """Tests for project_monthly_cost function."""

    def test_monthly_projection(self):
        """Test monthly cost projection."""
        projection = project_monthly_cost(
            daily_requests=100,
            avg_input_tokens=500,
            avg_output_tokens=200,
        )

        assert "daily_cost" in projection
        assert "weekly_cost" in projection
        assert "monthly_cost" in projection
        assert projection["monthly_cost"] > projection["weekly_cost"] > projection["daily_cost"]

    def test_projection_with_model_distribution(self):
        """Test projection with specific model distribution."""
        haiku = CLAUDE_MODELS[ModelTier.HAIKU]
        sonnet = CLAUDE_MODELS[ModelTier.SONNET]

        projection = project_monthly_cost(
            daily_requests=100,
            avg_input_tokens=500,
            avg_output_tokens=200,
            model_distribution={haiku: 0.7, sonnet: 0.3},
        )

        assert projection["monthly_cost"] > 0


class TestGetCostOptimizationRecommendations:
    """Tests for get_cost_optimization_recommendations function."""

    def test_recommendations_empty_records(self):
        """Test recommendations with empty records."""
        recommendations = get_cost_optimization_recommendations([])

        assert isinstance(recommendations, list)
        assert len(recommendations) == 0

    def test_recommendations_return_list(self):
        """Test that recommendations return a list."""
        from datetime import datetime

        sonnet = CLAUDE_MODELS[ModelTier.SONNET]
        records = [
            {
                "model": sonnet,
                "task_type": "classification",
                "complexity_score": 0.2,
                "input_tokens": 100,
                "output_tokens": 50,
                "total_cost": 0.01,
                "timestamp": datetime.utcnow(),
            }
        ]

        recommendations = get_cost_optimization_recommendations(records)

        assert isinstance(recommendations, list)


class TestFormatCost:
    """Tests for format_cost function."""

    def test_format_small_cost(self):
        """Test formatting small costs."""
        formatted = format_cost(0.001)

        assert "$" in formatted
        assert "0.001" in formatted

    def test_format_large_cost(self):
        """Test formatting larger costs."""
        formatted = format_cost(10.50)

        assert "$" in formatted
        assert "10.50" in formatted

    def test_format_very_small_cost(self):
        """Test formatting very small costs."""
        formatted = format_cost(0.0001)

        assert "$" in formatted
