"""Pricing module for cost estimation and tracking."""

from __future__ import annotations

from datetime import datetime, timedelta
from typing import Optional, Union

from src.core.models import (
    CLAUDE_MODELS,
    MODEL_PRICING,
    CostEstimate,
    ModelTier,
)


def get_model_pricing(model: str) -> dict[str, float | int]:
    """Get pricing information for a model.

    Args:
        model: Model identifier

    Returns:
        Dictionary with pricing info (input_per_1k, output_per_1k, etc.)
    """
    pricing = MODEL_PRICING.get(model)
    if pricing is None:
        # Default to Sonnet pricing
        pricing = MODEL_PRICING[CLAUDE_MODELS[ModelTier.SONNET]]
    return pricing


def estimate_cost(
    model: str,
    input_tokens: int,
    output_tokens: int,
) -> CostEstimate:
    """Estimate cost for a request.

    Args:
        model: Model identifier
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens (estimated)

    Returns:
        CostEstimate with input, output, and total costs
    """
    return CostEstimate.calculate(model, input_tokens, output_tokens)


def compare_model_costs(
    input_tokens: int,
    output_tokens: int,
) -> dict[str, CostEstimate]:
    """Compare costs across all available models.

    Args:
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens (estimated)

    Returns:
        Dictionary mapping model identifiers to cost estimates
    """
    costs = {}
    for tier in ModelTier:
        model = CLAUDE_MODELS[tier]
        costs[model] = estimate_cost(model, input_tokens, output_tokens)
    return costs


def calculate_savings(
    actual_model: str,
    alternative_model: str,
    input_tokens: int,
    output_tokens: int,
) -> dict[str, float]:
    """Calculate savings from using one model over another.

    Args:
        actual_model: Model actually used
        alternative_model: Alternative model to compare
        input_tokens: Number of input tokens
        output_tokens: Number of output tokens

    Returns:
        Dictionary with absolute and percentage savings
    """
    actual_cost = estimate_cost(actual_model, input_tokens, output_tokens)
    alternative_cost = estimate_cost(alternative_model, input_tokens, output_tokens)

    savings_absolute = alternative_cost.total_cost - actual_cost.total_cost
    savings_percentage = (
        (savings_absolute / alternative_cost.total_cost * 100)
        if alternative_cost.total_cost > 0
        else 0
    )

    return {
        "actual_cost": actual_cost.total_cost,
        "alternative_cost": alternative_cost.total_cost,
        "savings_absolute": savings_absolute,
        "savings_percentage": savings_percentage,
    }


def project_monthly_cost(
    daily_requests: int,
    avg_input_tokens: int,
    avg_output_tokens: int,
    model_distribution: Optional[dict[str, float]] = None,
) -> dict[str, float]:
    """Project monthly costs based on usage patterns.

    Args:
        daily_requests: Average number of requests per day
        avg_input_tokens: Average input tokens per request
        avg_output_tokens: Average output tokens per request
        model_distribution: Optional dict mapping models to usage percentage
            (e.g., {"haiku": 0.4, "sonnet": 0.5, "opus": 0.1})
            If not provided, assumes 100% Sonnet usage

    Returns:
        Dictionary with daily, weekly, and monthly cost projections
    """
    if model_distribution is None:
        model_distribution = {CLAUDE_MODELS[ModelTier.SONNET]: 1.0}

    # Normalize distribution
    total_pct = sum(model_distribution.values())
    if total_pct != 1.0:
        model_distribution = {k: v / total_pct for k, v in model_distribution.items()}

    # Calculate cost per request
    cost_per_request = 0.0
    for model, pct in model_distribution.items():
        model_cost = estimate_cost(model, avg_input_tokens, avg_output_tokens)
        cost_per_request += model_cost.total_cost * pct

    daily_cost = daily_requests * cost_per_request
    weekly_cost = daily_cost * 7
    monthly_cost = daily_cost * 30

    return {
        "cost_per_request": cost_per_request,
        "daily_cost": round(daily_cost, 2),
        "weekly_cost": round(weekly_cost, 2),
        "monthly_cost": round(monthly_cost, 2),
        "model_distribution": model_distribution,
    }


def get_cost_optimization_recommendations(
    usage_records: list[dict],
    lookback_days: int = 7,
) -> list[dict]:
    """Generate cost optimization recommendations based on usage history.

    Args:
        usage_records: List of usage records with model, task_type, tokens, cost
        lookback_days: Number of days to analyze

    Returns:
        List of optimization recommendations
    """
    recommendations = []

    if not usage_records:
        return recommendations

    # Filter to lookback period
    cutoff = datetime.utcnow() - timedelta(days=lookback_days)
    recent_records = [
        r for r in usage_records
        if r.get("timestamp", datetime.utcnow()) >= cutoff
    ]

    if not recent_records:
        return recommendations

    # Analyze usage patterns
    sonnet_model = CLAUDE_MODELS[ModelTier.SONNET]
    opus_model = CLAUDE_MODELS[ModelTier.OPUS]
    haiku_model = CLAUDE_MODELS[ModelTier.HAIKU]

    # Find classification/extraction tasks using Sonnet that could use Haiku
    expensive_simple_tasks = [
        r for r in recent_records
        if r.get("model") in [sonnet_model, opus_model]
        and r.get("task_type") in ["classification", "extraction"]
        and r.get("complexity_score", 1.0) < 0.5
    ]

    if expensive_simple_tasks:
        current_cost = sum(r.get("total_cost", 0) for r in expensive_simple_tasks)
        # Estimate Haiku cost
        potential_cost = sum(
            estimate_cost(
                haiku_model,
                r.get("input_tokens", 0),
                r.get("output_tokens", 0)
            ).total_cost
            for r in expensive_simple_tasks
        )
        savings = current_cost - potential_cost

        if savings > 0:
            recommendations.append({
                "type": "model_downgrade",
                "title": "Simple tasks using expensive models",
                "description": f"Found {len(expensive_simple_tasks)} classification/extraction tasks using Sonnet/Opus that could use Haiku",
                "current_cost_per_day": round(current_cost / lookback_days, 2),
                "projected_cost_per_day": round(potential_cost / lookback_days, 2),
                "savings_per_day": round(savings / lookback_days, 2),
                "action": "Route low-complexity classification/extraction tasks to Haiku",
            })

    # Find Opus usage for non-reasoning tasks
    opus_non_reasoning = [
        r for r in recent_records
        if r.get("model") == opus_model
        and r.get("task_type") not in ["reasoning", "code"]
    ]

    if opus_non_reasoning:
        current_cost = sum(r.get("total_cost", 0) for r in opus_non_reasoning)
        potential_cost = sum(
            estimate_cost(
                sonnet_model,
                r.get("input_tokens", 0),
                r.get("output_tokens", 0)
            ).total_cost
            for r in opus_non_reasoning
        )
        savings = current_cost - potential_cost

        if savings > 0:
            recommendations.append({
                "type": "model_downgrade",
                "title": "Opus used for non-reasoning tasks",
                "description": f"Found {len(opus_non_reasoning)} non-reasoning tasks using Opus that could use Sonnet",
                "current_cost_per_day": round(current_cost / lookback_days, 2),
                "projected_cost_per_day": round(potential_cost / lookback_days, 2),
                "savings_per_day": round(savings / lookback_days, 2),
                "action": "Route non-reasoning tasks to Sonnet",
            })

    return recommendations


def format_cost(cost: float, currency: str = "USD") -> str:
    """Format a cost value for display.

    Args:
        cost: Cost value
        currency: Currency code

    Returns:
        Formatted cost string
    """
    if currency == "USD":
        if cost < 0.01:
            return f"${cost:.4f}"
        elif cost < 1:
            return f"${cost:.3f}"
        else:
            return f"${cost:.2f}"
    return f"{cost:.4f} {currency}"
