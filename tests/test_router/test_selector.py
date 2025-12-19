"""Tests for model selector."""

import pytest

from src.core.models import (
    ModelTier,
    RoutingConstraints,
    RoutingRequest,
    CLAUDE_MODELS,
)
from src.core.router.selector import select_model


class TestSelectModel:
    """Tests for select_model function."""

    def test_low_complexity_routes_to_haiku(self):
        """Test that low complexity scores route to Haiku."""
        request = RoutingRequest(prompt="Is this spam? Yes or no.")

        decision = select_model(request)

        # Simple binary classification should use Haiku
        assert decision.selected_model == CLAUDE_MODELS[ModelTier.HAIKU]

    def test_high_complexity_routes_to_opus(self):
        """Test that high complexity scores route to Opus."""
        request = RoutingRequest(
            prompt="""Analyze the trade-offs between microservices and monolithic
            architectures for a financial services company. Consider scalability,
            maintainability, compliance requirements, and deployment complexity.
            Provide step-by-step reasoning with pros and cons analysis.""",
            system_prompt="You are a senior software architect.",
            max_tokens=4000,
        )

        decision = select_model(request)

        # Complex reasoning should use Opus or Sonnet
        assert decision.selected_model in [
            CLAUDE_MODELS[ModelTier.OPUS],
            CLAUDE_MODELS[ModelTier.SONNET],
        ]

    def test_decision_contains_reasoning(self):
        """Test that decision includes reasoning."""
        request = RoutingRequest(prompt="Test prompt")

        decision = select_model(request)

        assert decision.reasoning is not None
        assert len(decision.reasoning) > 0

    def test_decision_contains_complexity_score(self):
        """Test that decision includes complexity score."""
        request = RoutingRequest(prompt="Test prompt")

        decision = select_model(request)

        assert decision.complexity_score is not None
        assert 0.0 <= decision.complexity_score <= 1.0

    def test_decision_contains_task_type(self):
        """Test that decision includes detected task type."""
        request = RoutingRequest(prompt="Summarize this document")

        decision = select_model(request)

        assert decision.task_type is not None

    def test_decision_contains_cost_estimate(self):
        """Test that decision includes cost estimate."""
        request = RoutingRequest(prompt="Test prompt", max_tokens=500)

        decision = select_model(request)

        assert decision.estimated_cost is not None
        assert decision.estimated_cost.total_cost >= 0

    def test_decision_contains_alternatives(self):
        """Test that decision includes alternatives."""
        request = RoutingRequest(prompt="Test prompt")

        decision = select_model(request)

        assert decision.alternatives is not None
        assert isinstance(decision.alternatives, list)


class TestSelectModelWithConstraints:
    """Tests for select_model with constraints."""

    def test_latency_constraint_prefers_faster(self):
        """Test that latency constraints prefer faster models."""
        request = RoutingRequest(
            prompt="Complex analysis task requiring deep thinking",
            constraints=RoutingConstraints(max_latency_ms=400),
        )

        decision = select_model(request)

        # Should prefer Haiku due to latency constraint
        assert decision.selected_model == CLAUDE_MODELS[ModelTier.HAIKU]

    def test_cost_constraint_prefers_cheaper(self):
        """Test that cost constraints prefer cheaper models."""
        request = RoutingRequest(
            prompt="Classify this text into a category",  # Simple task, not reasoning
            max_tokens=500,  # Smaller output
            constraints=RoutingConstraints(max_cost_per_request=0.0001),  # Very low cost limit
        )

        decision = select_model(request)

        # Should prefer cheaper models due to cost constraint
        # Haiku is the cheapest option
        assert decision.selected_model == CLAUDE_MODELS[ModelTier.HAIKU]

    def test_quality_constraint_prefers_opus(self):
        """Test that quality constraints prefer Opus."""
        request = RoutingRequest(
            prompt="Simple question",
            constraints=RoutingConstraints(require_highest_quality=True),
        )

        decision = select_model(request)

        # Should use Opus due to quality constraint
        assert decision.selected_model == CLAUDE_MODELS[ModelTier.OPUS]

    def test_excluded_models_respected(self):
        """Test that excluded models are not selected."""
        haiku_model = CLAUDE_MODELS[ModelTier.HAIKU]
        request = RoutingRequest(
            prompt="Is this spam?",
            constraints=RoutingConstraints(excluded_models=[haiku_model]),
        )

        decision = select_model(request)

        assert decision.selected_model != haiku_model


class TestSelectModelForTaskTypes:
    """Tests for task-specific model selection."""

    def test_classification_task_prefers_haiku(self):
        """Test that simple classification uses Haiku."""
        request = RoutingRequest(
            prompt="Classify this email as spam or not spam: 'You won a prize!'",
        )

        decision = select_model(request)

        # Simple classification should use Haiku
        assert decision.selected_model == CLAUDE_MODELS[ModelTier.HAIKU]

    def test_reasoning_task_prefers_opus(self):
        """Test that reasoning tasks prefer Opus."""
        request = RoutingRequest(
            prompt="""Analyze step by step why the following argument is flawed.
            Consider multiple perspectives and provide a comprehensive evaluation.
            Explain your reasoning chain in detail.""",
            max_tokens=3000,
        )

        decision = select_model(request)

        # Complex reasoning should use Opus or Sonnet
        assert decision.selected_model in [
            CLAUDE_MODELS[ModelTier.OPUS],
            CLAUDE_MODELS[ModelTier.SONNET],
        ]

    def test_code_task_uses_sonnet(self):
        """Test that code tasks use Sonnet by default."""
        request = RoutingRequest(
            prompt="Write a Python function to implement a binary search algorithm",
            max_tokens=1000,
        )

        decision = select_model(request)

        # Code tasks should use Sonnet
        assert decision.selected_model in [
            CLAUDE_MODELS[ModelTier.SONNET],
            CLAUDE_MODELS[ModelTier.OPUS],
        ]
