"""Complexity scoring for intelligent model routing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Optional, Tuple

from src.core.clients.anthropic import AnthropicClient
from src.core.models import RoutingRequest, TaskType
from src.core.router.classifier import classify_task, get_task_complexity_weight


@dataclass
class ComplexityBreakdown:
    """Breakdown of complexity score components."""

    input_length_score: float
    output_length_score: float
    task_type_score: float
    instruction_complexity_score: float
    domain_specificity_score: float
    reasoning_depth_score: float
    total_score: float

    def to_dict(self) -> dict[str, float]:
        """Convert to dictionary."""
        return {
            "input_length": self.input_length_score,
            "output_length": self.output_length_score,
            "task_type": self.task_type_score,
            "instruction_complexity": self.instruction_complexity_score,
            "domain_specificity": self.domain_specificity_score,
            "reasoning_depth": self.reasoning_depth_score,
            "total": self.total_score,
        }


# Scoring weights (must sum to 1.0)
SCORING_WEIGHTS = {
    "input_length": 0.15,
    "output_length": 0.10,
    "task_type": 0.25,
    "instruction_complexity": 0.20,
    "domain_specificity": 0.15,
    "reasoning_depth": 0.15,
}

# Keywords indicating complex instructions
COMPLEX_INSTRUCTION_INDICATORS = [
    "analyze",
    "compare",
    "evaluate",
    "synthesize",
    "critique",
    "step-by-step",
    "step by step",
    "reasoning",
    "explain why",
    "trade-offs",
    "trade offs",
    "tradeoffs",
    "multiple perspectives",
    "nuanced",
    "comprehensive",
    "detailed",
    "thorough",
    "in-depth",
    "in depth",
    "carefully",
    "systematically",
    "rigorously",
]

# Keywords indicating specialized domains
SPECIALIZED_DOMAINS = [
    "legal",
    "medical",
    "financial",
    "scientific",
    "technical",
    "regulatory",
    "compliance",
    "clinical",
    "pharmaceutical",
    "healthcare",
    "insurance",
    "investment",
    "securities",
    "patent",
    "tax",
    "audit",
    "engineering",
    "architecture",
    "biotechnology",
    "genomic",
]

# Keywords indicating reasoning depth
REASONING_INDICATORS = [
    "if",
    "then",
    "because",
    "therefore",
    "however",
    "although",
    "first",
    "second",
    "third",
    "finally",
    "in conclusion",
    "consequently",
    "furthermore",
    "moreover",
    "nevertheless",
    "on the other hand",
    "as a result",
    "due to",
    "given that",
    "assuming",
    "implies",
    "suggests",
    "indicates",
]


def estimate_tokens(text: str) -> int:
    """Estimate token count for text.

    Args:
        text: Text to estimate tokens for

    Returns:
        Estimated token count
    """
    return AnthropicClient.count_tokens(text)


def _score_input_length(input_tokens: int) -> float:
    """Score based on input length.

    Args:
        input_tokens: Estimated input token count

    Returns:
        Score from 0.0 to 1.0
    """
    if input_tokens < 500:
        return 0.2
    elif input_tokens < 2000:
        return 0.5
    elif input_tokens < 10000:
        return 0.7
    else:
        return 1.0


def _score_output_length(max_tokens: Optional[int]) -> float:
    """Score based on expected output length.

    Args:
        max_tokens: Maximum tokens requested for output

    Returns:
        Score from 0.0 to 1.0
    """
    if max_tokens is None:
        return 0.5  # Default to medium when not specified

    if max_tokens < 200:
        return 0.2
    elif max_tokens < 1000:
        return 0.5
    else:
        return 1.0


def _score_instruction_complexity(text: str) -> float:
    """Score based on instruction complexity indicators.

    Args:
        text: Combined prompt text (lowercase)

    Returns:
        Score from 0.0 to 1.0
    """
    indicator_count = sum(1 for ind in COMPLEX_INSTRUCTION_INDICATORS if ind in text)
    # Normalize: 5+ indicators = max score
    return min(indicator_count / 5, 1.0)


def _score_domain_specificity(text: str) -> float:
    """Score based on domain-specific terminology.

    Args:
        text: Combined prompt text (lowercase)

    Returns:
        Score from 0.0 to 1.0
    """
    domain_count = sum(1 for domain in SPECIALIZED_DOMAINS if domain in text)
    # Normalize: 3+ domain terms = max score
    return min(domain_count / 3, 1.0)


def _score_reasoning_depth(text: str) -> float:
    """Score based on reasoning depth indicators.

    Args:
        text: Combined prompt text (lowercase)

    Returns:
        Score from 0.0 to 1.0
    """
    reasoning_count = sum(1 for r in REASONING_INDICATORS if r in text)
    # Normalize: 6+ reasoning terms = max score
    return min(reasoning_count / 6, 1.0)


def calculate_complexity_score(
    request: RoutingRequest,
    task_type: Optional[TaskType] = None,
) -> tuple[float, ComplexityBreakdown]:
    """Calculate complexity score for a routing request.

    Uses weighted scoring across multiple dimensions:
    - Input length (15%)
    - Output length (10%)
    - Task type (25%)
    - Instruction complexity (20%)
    - Domain specificity (15%)
    - Reasoning depth (15%)

    Args:
        request: The routing request to score
        task_type: Pre-classified task type (if available)

    Returns:
        Tuple of (complexity_score, breakdown)
    """
    # Combine prompts for text analysis
    full_text = request.prompt.lower()
    if request.system_prompt:
        full_text = f"{request.system_prompt.lower()} {full_text}"

    # Estimate input tokens
    input_text = request.prompt
    if request.system_prompt:
        input_text = f"{request.system_prompt}\n\n{input_text}"
    input_tokens = estimate_tokens(input_text)

    # Classify task type if not provided
    if task_type is None:
        task_type = classify_task(
            prompt=request.prompt,
            system_prompt=request.system_prompt,
            explicit_type=request.task_type,
        )

    # Calculate individual scores
    input_length_score = _score_input_length(input_tokens)
    output_length_score = _score_output_length(request.max_tokens)
    task_type_score = get_task_complexity_weight(task_type)
    instruction_complexity_score = _score_instruction_complexity(full_text)
    domain_specificity_score = _score_domain_specificity(full_text)
    reasoning_depth_score = _score_reasoning_depth(full_text)

    # Calculate weighted total
    total_score = (
        input_length_score * SCORING_WEIGHTS["input_length"]
        + output_length_score * SCORING_WEIGHTS["output_length"]
        + task_type_score * SCORING_WEIGHTS["task_type"]
        + instruction_complexity_score * SCORING_WEIGHTS["instruction_complexity"]
        + domain_specificity_score * SCORING_WEIGHTS["domain_specificity"]
        + reasoning_depth_score * SCORING_WEIGHTS["reasoning_depth"]
    )

    # Ensure score is in valid range
    total_score = min(max(total_score, 0.0), 1.0)

    breakdown = ComplexityBreakdown(
        input_length_score=input_length_score,
        output_length_score=output_length_score,
        task_type_score=task_type_score,
        instruction_complexity_score=instruction_complexity_score,
        domain_specificity_score=domain_specificity_score,
        reasoning_depth_score=reasoning_depth_score,
        total_score=total_score,
    )

    return total_score, breakdown
