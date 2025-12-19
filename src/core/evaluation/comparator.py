"""Model and prompt comparison functionality."""

from __future__ import annotations

import asyncio
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

from src.core.clients.anthropic import get_anthropic_client
from src.core.evaluation.judge import EvaluationResult, evaluate_response
from src.core.models import CLAUDE_MODELS, CostEstimate, ModelTier, TokenUsage


@dataclass
class ModelResponse:
    """Response from a single model."""

    model: str
    content: str
    usage: TokenUsage
    cost: CostEstimate
    latency_ms: int
    evaluation: Optional[EvaluationResult] = None


@dataclass
class ModelComparisonResult:
    """Result of comparing multiple models."""

    prompt: str
    system_prompt: Optional[str]
    responses: list[ModelResponse]
    winner: str
    winner_reasoning: str
    comparison_summary: dict[str, Any]


@dataclass
class PromptComparisonResult:
    """Result of comparing multiple prompts."""

    prompts: list[str]
    model: str
    test_inputs: list[str]
    results: list[dict[str, Any]]
    winner_prompt: str
    winner_reasoning: str


async def compare_models(
    prompt: str,
    models: Optional[list[str]] = None,
    system_prompt: Optional[str] = None,
    max_tokens: int = 1024,
    temperature: float = 1.0,
    num_runs: int = 1,
    evaluate: bool = True,
    judge_model: str = CLAUDE_MODELS[ModelTier.SONNET],
) -> ModelComparisonResult:
    """Compare responses from multiple models.

    Args:
        prompt: The prompt to test
        models: List of models to compare (default: all three tiers)
        system_prompt: Optional system prompt
        max_tokens: Maximum tokens for responses
        temperature: Sampling temperature
        num_runs: Number of runs per model (for consistency)
        evaluate: Whether to evaluate responses with LLM-as-judge
        judge_model: Model to use as judge

    Returns:
        ModelComparisonResult with all responses and comparison
    """
    if models is None:
        models = [
            CLAUDE_MODELS[ModelTier.HAIKU],
            CLAUDE_MODELS[ModelTier.SONNET],
            CLAUDE_MODELS[ModelTier.OPUS],
        ]

    client = get_anthropic_client()
    responses = []

    # Run each model
    for model in models:
        # Run multiple times if requested
        run_results = []
        for _ in range(num_runs):
            result = await client.complete_async(
                prompt=prompt,
                model=model,
                system_prompt=system_prompt,
                max_tokens=max_tokens,
                temperature=temperature,
            )
            run_results.append(result)

        # Use the last run (or average for metrics)
        last_result = run_results[-1]

        # Average metrics across runs
        avg_latency = sum(r["latency_ms"] for r in run_results) // len(run_results)

        model_response = ModelResponse(
            model=model,
            content=last_result["content"],
            usage=last_result["usage"],
            cost=last_result["cost"],
            latency_ms=avg_latency,
        )

        # Evaluate if requested
        if evaluate:
            evaluation = evaluate_response(
                original_prompt=prompt,
                response=last_result["content"],
                system_prompt=system_prompt,
                judge_model=judge_model,
            )
            model_response.evaluation = evaluation

        responses.append(model_response)

    # Determine winner
    if evaluate:
        # Winner is highest overall score
        best_response = max(responses, key=lambda r: r.evaluation.overall_score if r.evaluation else 0)
        winner = best_response.model
        winner_score = best_response.evaluation.overall_score if best_response.evaluation else 0

        # Build reasoning
        scores = {r.model: r.evaluation.overall_score for r in responses if r.evaluation}
        winner_reasoning = f"Winner: {winner} with score {winner_score:.2f}. "
        winner_reasoning += "Scores: " + ", ".join(
            f"{m.split('-')[1]}: {s:.2f}" for m, s in scores.items()
        )
    else:
        # Without evaluation, compare on cost/latency
        cheapest = min(responses, key=lambda r: r.cost.total_cost)
        winner = cheapest.model
        winner_reasoning = f"Cheapest option: {winner} at ${cheapest.cost.total_cost:.4f}"

    # Build comparison summary
    summary = {
        "models_compared": len(responses),
        "metrics": {
            r.model: {
                "latency_ms": r.latency_ms,
                "cost": r.cost.total_cost,
                "tokens": r.usage.total_tokens,
                "quality_score": r.evaluation.overall_score if r.evaluation else None,
            }
            for r in responses
        },
    }

    return ModelComparisonResult(
        prompt=prompt,
        system_prompt=system_prompt,
        responses=responses,
        winner=winner,
        winner_reasoning=winner_reasoning,
        comparison_summary=summary,
    )


async def compare_prompts(
    prompts: list[str],
    model: str,
    test_inputs: list[str],
    system_prompt: Optional[str] = None,
    max_tokens: int = 1024,
    temperature: float = 1.0,
    evaluate: bool = True,
    judge_model: str = CLAUDE_MODELS[ModelTier.SONNET],
) -> PromptComparisonResult:
    """Compare different prompts on the same inputs.

    Args:
        prompts: List of prompt templates to compare (use {input} for test input)
        model: Model to use for all tests
        test_inputs: List of test inputs to try
        system_prompt: Optional system prompt
        max_tokens: Maximum tokens for responses
        temperature: Sampling temperature
        evaluate: Whether to evaluate responses
        judge_model: Model to use as judge

    Returns:
        PromptComparisonResult with all results
    """
    client = get_anthropic_client()
    results = []
    prompt_scores = {p: [] for p in prompts}

    for test_input in test_inputs:
        input_results = {"input": test_input, "responses": {}}

        for prompt_template in prompts:
            # Format prompt with input
            if "{input}" in prompt_template:
                formatted_prompt = prompt_template.format(input=test_input)
            else:
                formatted_prompt = f"{prompt_template}\n\nInput: {test_input}"

            # Get response
            result = await client.complete_async(
                prompt=formatted_prompt,
                model=model,
                system_prompt=system_prompt,
                max_tokens=max_tokens,
                temperature=temperature,
            )

            response_data = {
                "content": result["content"],
                "latency_ms": result["latency_ms"],
                "cost": result["cost"].total_cost,
            }

            # Evaluate if requested
            if evaluate:
                evaluation = evaluate_response(
                    original_prompt=formatted_prompt,
                    response=result["content"],
                    system_prompt=system_prompt,
                    judge_model=judge_model,
                )
                response_data["evaluation"] = {
                    "score": evaluation.overall_score,
                    "assessment": evaluation.overall_assessment,
                }
                prompt_scores[prompt_template].append(evaluation.overall_score)

            input_results["responses"][prompt_template] = response_data

        results.append(input_results)

    # Determine winner
    if evaluate:
        avg_scores = {p: sum(s) / len(s) if s else 0 for p, s in prompt_scores.items()}
        winner_prompt = max(avg_scores, key=avg_scores.get)
        winner_score = avg_scores[winner_prompt]
        winner_reasoning = f"Average score: {winner_score:.2f} across {len(test_inputs)} test inputs"
    else:
        winner_prompt = prompts[0]
        winner_reasoning = "No evaluation performed"

    return PromptComparisonResult(
        prompts=prompts,
        model=model,
        test_inputs=test_inputs,
        results=results,
        winner_prompt=winner_prompt,
        winner_reasoning=winner_reasoning,
    )


def compare_models_sync(
    prompt: str,
    models: Optional[list[str]] = None,
    **kwargs,
) -> ModelComparisonResult:
    """Synchronous wrapper for compare_models."""
    return asyncio.run(compare_models(prompt, models, **kwargs))


def compare_prompts_sync(
    prompts: list[str],
    model: str,
    test_inputs: list[str],
    **kwargs,
) -> PromptComparisonResult:
    """Synchronous wrapper for compare_prompts."""
    return asyncio.run(compare_prompts(prompts, model, test_inputs, **kwargs))
