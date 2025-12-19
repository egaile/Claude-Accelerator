"""Model selection logic for intelligent routing."""

from __future__ import annotations

from typing import Optional, Union

from src.config import get_settings
from src.core.models import (
    CLAUDE_MODELS,
    MODEL_PRICING,
    CostEstimate,
    ModelAlternative,
    ModelTier,
    RoutingConstraints,
    RoutingDecision,
    RoutingRequest,
    TaskType,
)
from src.core.router.classifier import classify_task
from src.core.router.pricing import estimate_cost
from src.core.router.scorer import calculate_complexity_score, estimate_tokens


# Task-specific model preferences
TASK_MODEL_PREFERENCES: dict[TaskType, dict[str, str | float]] = {
    TaskType.CLASSIFICATION: {
        "default": CLAUDE_MODELS[ModelTier.HAIKU],
        "threshold": 0.7,  # Use Sonnet above this complexity
    },
    TaskType.EXTRACTION: {
        "default": CLAUDE_MODELS[ModelTier.HAIKU],
        "threshold": 0.6,
    },
    TaskType.SUMMARIZATION: {
        "default": CLAUDE_MODELS[ModelTier.SONNET],
        "threshold": 0.5,
    },
    TaskType.TRANSLATION: {
        "default": CLAUDE_MODELS[ModelTier.SONNET],
        "threshold": 0.6,
    },
    TaskType.CONVERSATION: {
        "default": CLAUDE_MODELS[ModelTier.SONNET],
        "threshold": 0.6,
    },
    TaskType.GENERATION: {
        "default": CLAUDE_MODELS[ModelTier.SONNET],
        "threshold": 0.5,
    },
    TaskType.CODE: {
        "default": CLAUDE_MODELS[ModelTier.SONNET],
        "threshold": 0.3,  # Prefer Sonnet for most code tasks
    },
    TaskType.REASONING: {
        "default": CLAUDE_MODELS[ModelTier.OPUS],
        "threshold": 0.2,  # Almost always use Opus for reasoning
    },
}


def _get_model_latency(model: str) -> int:
    """Get estimated latency for a model.

    Args:
        model: Model identifier

    Returns:
        Estimated latency in milliseconds
    """
    pricing = MODEL_PRICING.get(model)
    if pricing:
        return pricing["avg_latency_ms"]
    return 800  # Default to Sonnet latency


def _check_constraints(
    model: str,
    constraints: Optional[RoutingConstraints],
    input_tokens: int,
    output_tokens: int,
) -> tuple[bool, str]:
    """Check if a model satisfies the given constraints.

    Args:
        model: Model identifier
        constraints: Routing constraints
        input_tokens: Estimated input tokens
        output_tokens: Estimated output tokens

    Returns:
        Tuple of (satisfies_constraints, reason)
    """
    if constraints is None:
        return True, ""

    # Check latency constraint
    if constraints.max_latency_ms:
        model_latency = _get_model_latency(model)
        if model_latency > constraints.max_latency_ms:
            return False, f"Model latency ({model_latency}ms) exceeds maximum ({constraints.max_latency_ms}ms)"

    # Check cost constraint
    if constraints.max_cost_per_request:
        cost = estimate_cost(model, input_tokens, output_tokens)
        if cost.total_cost > constraints.max_cost_per_request:
            return False, f"Estimated cost (${cost.total_cost:.4f}) exceeds maximum (${constraints.max_cost_per_request:.4f})"

    # Check excluded models
    if constraints.excluded_models and model in constraints.excluded_models:
        return False, f"Model {model} is in excluded list"

    # Check preferred models (if specified, model must be in list)
    if constraints.preferred_models and model not in constraints.preferred_models:
        return False, f"Model {model} is not in preferred list"

    return True, ""


def _generate_alternatives(
    selected_model: str,
    task_type: TaskType,
    input_tokens: int,
    output_tokens: int,
    constraints: Optional[RoutingConstraints],
) -> list[ModelAlternative]:
    """Generate alternative model recommendations.

    Args:
        selected_model: The selected model
        task_type: The task type
        input_tokens: Estimated input tokens
        output_tokens: Estimated output tokens
        constraints: Routing constraints

    Returns:
        List of alternative models with trade-offs
    """
    alternatives = []

    for tier in ModelTier:
        model = CLAUDE_MODELS[tier]
        if model == selected_model:
            continue

        # Check if alternative satisfies constraints
        satisfies, _ = _check_constraints(model, constraints, input_tokens, output_tokens)
        if not satisfies:
            continue

        cost = estimate_cost(model, input_tokens, output_tokens)
        latency = _get_model_latency(model)

        # Generate trade-off description
        selected_cost = estimate_cost(selected_model, input_tokens, output_tokens)
        cost_diff_pct = ((cost.total_cost - selected_cost.total_cost) / selected_cost.total_cost * 100) if selected_cost.total_cost > 0 else 0

        if tier == ModelTier.HAIKU:
            if cost_diff_pct < 0:
                trade_off = f"{abs(cost_diff_pct):.0f}% cheaper, faster, but may miss nuance"
            else:
                trade_off = "Fastest option, good for simple tasks"
        elif tier == ModelTier.SONNET:
            trade_off = "Balanced option: good quality and reasonable cost"
        else:  # OPUS
            if cost_diff_pct > 0:
                trade_off = f"{cost_diff_pct:.0f}% more expensive, but highest quality"
            else:
                trade_off = "Highest quality for complex reasoning tasks"

        alternatives.append(
            ModelAlternative(
                model=model,
                trade_off=trade_off,
                estimated_cost=cost,
                estimated_latency_ms=latency,
            )
        )

    return alternatives


def select_model(request: RoutingRequest) -> RoutingDecision:
    """Select the optimal model for a routing request.

    Implements three-tier routing:
    - Complexity < 0.3 → Claude 3 Haiku
    - Complexity 0.3-0.7 → Claude Sonnet 4
    - Complexity > 0.7 → Claude Opus 4

    Also considers:
    - Task-specific preferences
    - Hard constraints (latency, cost, quality)
    - Preferred/excluded models

    Args:
        request: The routing request

    Returns:
        RoutingDecision with model selection and reasoning
    """
    settings = get_settings()
    constraints = request.constraints

    # Classify task type
    task_type = classify_task(
        prompt=request.prompt,
        system_prompt=request.system_prompt,
        explicit_type=request.task_type,
    )

    # Calculate complexity score
    complexity_score, breakdown = calculate_complexity_score(request, task_type)

    # Estimate token counts
    input_text = request.prompt
    if request.system_prompt:
        input_text = f"{request.system_prompt}\n\n{input_text}"
    input_tokens = estimate_tokens(input_text)
    output_tokens = request.max_tokens or settings.default_max_tokens

    # Check hard constraints first
    if constraints:
        # Latency constraint -> prefer Haiku
        if constraints.max_latency_ms and constraints.max_latency_ms < 500:
            model = CLAUDE_MODELS[ModelTier.HAIKU]
            reason = "Latency constraint requires fastest model"
            satisfies, constraint_msg = _check_constraints(model, constraints, input_tokens, output_tokens)
            if satisfies:
                return _build_decision(
                    model, complexity_score, task_type, reason,
                    input_tokens, output_tokens, constraints
                )

        # Cost constraint -> prefer Haiku
        if constraints.max_cost_per_request and constraints.max_cost_per_request < 0.001:
            model = CLAUDE_MODELS[ModelTier.HAIKU]
            reason = "Cost constraint requires cheapest model"
            satisfies, constraint_msg = _check_constraints(model, constraints, input_tokens, output_tokens)
            if satisfies:
                return _build_decision(
                    model, complexity_score, task_type, reason,
                    input_tokens, output_tokens, constraints
                )

        # Quality constraint -> use Opus
        if constraints.require_highest_quality:
            model = CLAUDE_MODELS[ModelTier.OPUS]
            reason = "Quality constraint requires most capable model"
            satisfies, constraint_msg = _check_constraints(model, constraints, input_tokens, output_tokens)
            if satisfies:
                return _build_decision(
                    model, complexity_score, task_type, reason,
                    input_tokens, output_tokens, constraints
                )

    # Complexity-based selection with task preferences
    haiku_threshold = settings.routing_haiku_threshold
    sonnet_threshold = settings.routing_sonnet_threshold

    # Check task-specific preferences
    task_prefs = TASK_MODEL_PREFERENCES.get(task_type)
    if task_prefs:
        task_threshold = task_prefs.get("threshold", sonnet_threshold)
        # Adjust thresholds based on task type
        if task_type in [TaskType.CLASSIFICATION, TaskType.EXTRACTION]:
            # These tasks can often be done by Haiku unless complex
            if complexity_score < task_threshold:
                model = CLAUDE_MODELS[ModelTier.HAIKU]
                reason = f"Low complexity ({complexity_score:.2f}) {task_type.value} task - Haiku sufficient"
            else:
                model = CLAUDE_MODELS[ModelTier.SONNET]
                reason = f"Complex ({complexity_score:.2f}) {task_type.value} task - Sonnet recommended"
        elif task_type == TaskType.REASONING:
            # Almost always use Opus for reasoning
            if complexity_score > task_threshold:
                model = CLAUDE_MODELS[ModelTier.OPUS]
                reason = f"Reasoning task with complexity ({complexity_score:.2f}) - Opus recommended"
            else:
                model = CLAUDE_MODELS[ModelTier.SONNET]
                reason = f"Simple reasoning task ({complexity_score:.2f}) - Sonnet sufficient"
        else:
            # Standard complexity-based routing
            if complexity_score < haiku_threshold:
                model = CLAUDE_MODELS[ModelTier.HAIKU]
                reason = f"Low complexity ({complexity_score:.2f}) - Haiku sufficient"
            elif complexity_score < sonnet_threshold:
                model = CLAUDE_MODELS[ModelTier.SONNET]
                reason = f"Medium complexity ({complexity_score:.2f}) - Sonnet optimal"
            else:
                model = CLAUDE_MODELS[ModelTier.OPUS]
                reason = f"High complexity ({complexity_score:.2f}) - Opus recommended"
    else:
        # Standard complexity-based routing
        if complexity_score < haiku_threshold:
            model = CLAUDE_MODELS[ModelTier.HAIKU]
            reason = f"Low complexity ({complexity_score:.2f}) - Haiku sufficient"
        elif complexity_score < sonnet_threshold:
            model = CLAUDE_MODELS[ModelTier.SONNET]
            reason = f"Medium complexity ({complexity_score:.2f}) - Sonnet optimal"
        else:
            model = CLAUDE_MODELS[ModelTier.OPUS]
            reason = f"High complexity ({complexity_score:.2f}) - Opus recommended"

    # Verify selected model satisfies constraints
    satisfies, constraint_msg = _check_constraints(model, constraints, input_tokens, output_tokens)
    if not satisfies:
        # Try fallback models
        for tier in [ModelTier.SONNET, ModelTier.HAIKU]:
            fallback = CLAUDE_MODELS[tier]
            satisfies, _ = _check_constraints(fallback, constraints, input_tokens, output_tokens)
            if satisfies:
                model = fallback
                reason = f"Fallback to {tier.value} due to constraints: {constraint_msg}"
                break

    return _build_decision(
        model, complexity_score, task_type, reason,
        input_tokens, output_tokens, constraints
    )


def _build_decision(
    model: str,
    complexity_score: float,
    task_type: TaskType,
    reason: str,
    input_tokens: int,
    output_tokens: int,
    constraints: Optional[RoutingConstraints],
) -> RoutingDecision:
    """Build a complete routing decision.

    Args:
        model: Selected model
        complexity_score: Calculated complexity score
        task_type: Detected task type
        reason: Reasoning for selection
        input_tokens: Estimated input tokens
        output_tokens: Estimated output tokens
        constraints: Routing constraints

    Returns:
        Complete RoutingDecision
    """
    cost = estimate_cost(model, input_tokens, output_tokens)
    latency = _get_model_latency(model)
    alternatives = _generate_alternatives(
        model, task_type, input_tokens, output_tokens, constraints
    )

    return RoutingDecision(
        selected_model=model,
        complexity_score=complexity_score,
        task_type=task_type,
        reasoning=reason,
        estimated_cost=cost,
        estimated_latency_ms=latency,
        alternatives=alternatives,
    )
