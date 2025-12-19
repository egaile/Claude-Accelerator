"""Tests for complexity scorer."""

import pytest

from src.core.models import RoutingRequest, TaskType
from src.core.router.scorer import calculate_complexity_score


class TestComplexityScorer:
    """Tests for calculate_complexity_score function."""

    def test_simple_classification_low_complexity(self):
        """Test that simple classification has low complexity."""
        request = RoutingRequest(
            prompt="Is this email spam? Email: You won a prize!",
            max_tokens=100,
        )
        score, breakdown = calculate_complexity_score(request, TaskType.CLASSIFICATION)

        assert score < 0.4, f"Expected low complexity, got {score}"

    def test_complex_reasoning_high_complexity(self):
        """Test that complex reasoning has high complexity."""
        request = RoutingRequest(
            prompt="""Analyze the trade-offs between microservices and monolithic
            architectures for a financial services company. Consider scalability,
            maintainability, compliance requirements, and deployment complexity.
            Provide step-by-step reasoning for your recommendation.""",
            system_prompt="""You are a senior software architect with expertise
            in financial services regulations and cloud infrastructure.""",
            max_tokens=4000,
        )
        score, breakdown = calculate_complexity_score(request, TaskType.REASONING)

        assert score > 0.6, f"Expected high complexity, got {score}"

    def test_breakdown_components(self):
        """Test that breakdown contains all expected components."""
        request = RoutingRequest(
            prompt="Summarize this text",
            max_tokens=500,
        )
        score, breakdown = calculate_complexity_score(request)

        assert hasattr(breakdown, "input_length_score")
        assert hasattr(breakdown, "output_length_score")
        assert hasattr(breakdown, "task_type_score")
        assert hasattr(breakdown, "instruction_complexity_score")
        assert hasattr(breakdown, "domain_specificity_score")
        assert hasattr(breakdown, "reasoning_depth_score")
        assert hasattr(breakdown, "total_score")

        # Verify breakdown to_dict works
        breakdown_dict = breakdown.to_dict()
        assert "total" in breakdown_dict
        assert breakdown_dict["total"] == score

    def test_score_in_valid_range(self):
        """Test that score is always between 0 and 1."""
        test_cases = [
            RoutingRequest(prompt="Hi"),
            RoutingRequest(prompt="x" * 10000),
            RoutingRequest(
                prompt="Analyze and evaluate comprehensively",
                max_tokens=10000,
            ),
        ]

        for request in test_cases:
            score, _ = calculate_complexity_score(request)
            assert 0.0 <= score <= 1.0, f"Score {score} out of range"

    def test_domain_specificity_increases_score(self):
        """Test that domain-specific terms increase complexity."""
        generic_request = RoutingRequest(
            prompt="Tell me about this topic",
            max_tokens=500,
        )
        domain_request = RoutingRequest(
            prompt="Analyze the regulatory compliance and pharmaceutical implications",
            max_tokens=500,
        )

        generic_score, _ = calculate_complexity_score(generic_request)
        domain_score, _ = calculate_complexity_score(domain_request)

        assert domain_score > generic_score

    def test_long_input_increases_score(self):
        """Test that longer input increases complexity."""
        short_request = RoutingRequest(
            prompt="Short question",
            max_tokens=500,
        )
        long_request = RoutingRequest(
            prompt="A " * 1000 + "long question",
            max_tokens=500,
        )

        short_score, _ = calculate_complexity_score(short_request)
        long_score, _ = calculate_complexity_score(long_request)

        assert long_score > short_score
