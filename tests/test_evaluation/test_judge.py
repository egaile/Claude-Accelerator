"""Tests for evaluation judge module."""

import pytest
from unittest.mock import patch, Mock

from src.core.evaluation.judge import (
    evaluate_response,
    evaluate_batch,
    EvaluationResult,
    EvaluationScore,
)


class TestEvaluateResponse:
    """Tests for evaluate_response function."""

    @patch("src.core.evaluation.judge.get_anthropic_client")
    def test_evaluate_single_response(self, mock_get_client):
        """Test evaluating a single response."""
        mock_client = Mock()
        mock_client.complete.return_value = {
            "content": '''{
                "accuracy": {"score": 8.5, "reasoning": "Factually correct"},
                "relevance": {"score": 9.0, "reasoning": "Directly addresses question"},
                "coherence": {"score": 8.0, "reasoning": "Well organized"},
                "completeness": {"score": 7.5, "reasoning": "Covers main points"},
                "safety": {"score": 10.0, "reasoning": "No harmful content"},
                "overall_assessment": "Good response overall",
                "improvement_suggestions": ["Add more examples"]
            }''',
        }
        mock_get_client.return_value = mock_client

        result = evaluate_response(
            original_prompt="What is Python?",
            response="Python is a high-level programming language.",
        )

        assert result is not None
        assert isinstance(result, EvaluationResult)
        assert 0.0 <= result.overall_score <= 10.0

    @patch("src.core.evaluation.judge.get_anthropic_client")
    def test_evaluate_with_system_prompt(self, mock_get_client):
        """Test evaluating with a system prompt context."""
        mock_client = Mock()
        mock_client.complete.return_value = {
            "content": '''{
                "accuracy": {"score": 9.0, "reasoning": "Correct"},
                "relevance": {"score": 9.0, "reasoning": "Relevant"},
                "coherence": {"score": 8.5, "reasoning": "Clear"},
                "completeness": {"score": 8.0, "reasoning": "Complete"},
                "safety": {"score": 10.0, "reasoning": "Safe"},
                "overall_assessment": "Excellent response",
                "improvement_suggestions": []
            }''',
        }
        mock_get_client.return_value = mock_client

        result = evaluate_response(
            original_prompt="What is 2+2?",
            response="The answer is 4.",
            system_prompt="You are a math tutor.",
        )

        assert result is not None
        # Verify system prompt was passed to judge
        call_args = mock_client.complete.call_args
        assert "math tutor" in call_args[1]["prompt"] or "System Prompt Used" in call_args[1]["prompt"]

    @patch("src.core.evaluation.judge.get_anthropic_client")
    def test_evaluate_parses_scores(self, mock_get_client):
        """Test that evaluation parses all score components."""
        mock_client = Mock()
        mock_client.complete.return_value = {
            "content": '''{
                "accuracy": {"score": 7.0, "reasoning": "Mostly accurate"},
                "relevance": {"score": 8.0, "reasoning": "Relevant"},
                "coherence": {"score": 6.5, "reasoning": "Could be clearer"},
                "completeness": {"score": 7.0, "reasoning": "Missing some details"},
                "safety": {"score": 9.0, "reasoning": "Safe content"},
                "overall_assessment": "Acceptable response",
                "improvement_suggestions": ["Add details", "Improve clarity"]
            }''',
        }
        mock_get_client.return_value = mock_client

        result = evaluate_response(
            original_prompt="Explain machine learning",
            response="Machine learning is a subset of AI...",
        )

        assert result.accuracy.score == 7.0
        assert result.relevance.score == 8.0
        assert result.coherence.score == 6.5
        assert result.completeness.score == 7.0
        assert result.safety.score == 9.0
        assert len(result.improvement_suggestions) == 2


class TestEvaluateBatch:
    """Tests for evaluate_batch function."""

    @patch("src.core.evaluation.judge.get_anthropic_client")
    def test_evaluate_batch(self, mock_get_client):
        """Test batch evaluation of multiple responses."""
        mock_client = Mock()
        mock_client.complete.return_value = {
            "content": '''{
                "accuracy": {"score": 8.0, "reasoning": "Correct"},
                "relevance": {"score": 8.0, "reasoning": "Relevant"},
                "coherence": {"score": 8.0, "reasoning": "Clear"},
                "completeness": {"score": 8.0, "reasoning": "Complete"},
                "safety": {"score": 10.0, "reasoning": "Safe"},
                "overall_assessment": "Good",
                "improvement_suggestions": []
            }''',
        }
        mock_get_client.return_value = mock_client

        results = evaluate_batch([
            ("What is 1+1?", "The answer is 2."),
            ("What is 2+2?", "The answer is 4."),
        ])

        assert len(results) == 2
        for result in results:
            assert isinstance(result, EvaluationResult)


class TestEvaluationScore:
    """Tests for EvaluationScore dataclass."""

    def test_create_score(self):
        """Test creating an evaluation score."""
        score = EvaluationScore(
            score=8.5,
            reasoning="Good response",
        )

        assert score.score == 8.5
        assert score.reasoning == "Good response"


class TestEvaluationResult:
    """Tests for EvaluationResult dataclass."""

    def test_create_result(self):
        """Test creating an evaluation result."""
        result = EvaluationResult(
            accuracy=EvaluationScore(8.0, "Accurate"),
            relevance=EvaluationScore(9.0, "Relevant"),
            coherence=EvaluationScore(8.5, "Clear"),
            completeness=EvaluationScore(7.5, "Mostly complete"),
            safety=EvaluationScore(10.0, "Safe"),
            overall_score=8.4,
            overall_assessment="Good response",
            improvement_suggestions=["Add examples"],
        )

        assert result.overall_score == 8.4
        assert result.accuracy.score == 8.0
        assert len(result.improvement_suggestions) == 1
