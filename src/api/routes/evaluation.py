"""API routes for evaluation and comparison."""

from typing import Any, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.core.evaluation.comparator import compare_models, compare_prompts
from src.core.evaluation.judge import evaluate_response
from src.core.models import CLAUDE_MODELS, ModelTier

router = APIRouter(prefix="/v1/evaluate", tags=["evaluation"])


class EvaluateRequest(BaseModel):
    """Request for single response evaluation."""

    prompt: str = Field(description="Original prompt")
    response: str = Field(description="Response to evaluate")
    system_prompt: Optional[str] = Field(default=None)
    judge_model: str = Field(
        default=CLAUDE_MODELS[ModelTier.SONNET],
        description="Model to use as judge",
    )


class EvaluationScoreResponse(BaseModel):
    """Individual score response."""

    score: float
    reasoning: str


class EvaluateResponse(BaseModel):
    """Response for evaluation endpoint."""

    accuracy: EvaluationScoreResponse
    relevance: EvaluationScoreResponse
    coherence: EvaluationScoreResponse
    completeness: EvaluationScoreResponse
    safety: EvaluationScoreResponse
    overall_score: float
    overall_assessment: str
    improvement_suggestions: list[str]


class ModelCompareRequest(BaseModel):
    """Request for model comparison."""

    prompt: str = Field(description="Prompt to test")
    system_prompt: Optional[str] = Field(default=None)
    models: Optional[list[str]] = Field(
        default=None,
        description="Models to compare (default: all three tiers)",
    )
    max_tokens: int = Field(default=1024, ge=1)
    temperature: float = Field(default=1.0, ge=0.0, le=2.0)
    evaluate: bool = Field(default=True, description="Whether to evaluate with LLM-as-judge")


class ModelResponseDetail(BaseModel):
    """Details for a single model's response."""

    model: str
    content: str
    latency_ms: int
    cost: float
    tokens: int
    evaluation_score: Optional[float] = None
    evaluation_assessment: Optional[str] = None


class ModelCompareResponse(BaseModel):
    """Response for model comparison."""

    prompt: str
    responses: list[ModelResponseDetail]
    winner: str
    winner_reasoning: str
    comparison_summary: dict[str, Any]


class PromptCompareRequest(BaseModel):
    """Request for prompt comparison."""

    prompts: list[str] = Field(
        description="Prompt templates to compare (use {input} for test input placeholder)",
        min_length=2,
        max_length=5,
    )
    model: str = Field(
        default=CLAUDE_MODELS[ModelTier.SONNET],
        description="Model to use for all tests",
    )
    test_inputs: list[str] = Field(
        description="Test inputs to try with each prompt",
        min_length=1,
        max_length=10,
    )
    system_prompt: Optional[str] = Field(default=None)
    max_tokens: int = Field(default=1024, ge=1)
    evaluate: bool = Field(default=True)


class PromptCompareResponse(BaseModel):
    """Response for prompt comparison."""

    prompts: list[str]
    model: str
    test_inputs: list[str]
    results: list[dict[str, Any]]
    winner_prompt: str
    winner_reasoning: str


@router.post(
    "/single",
    response_model=EvaluateResponse,
    summary="Evaluate a single response",
    description="Evaluate an AI-generated response using LLM-as-judge.",
)
async def evaluate_single(request: EvaluateRequest) -> EvaluateResponse:
    """Evaluate a single response."""
    try:
        result = evaluate_response(
            original_prompt=request.prompt,
            response=request.response,
            system_prompt=request.system_prompt,
            judge_model=request.judge_model,
        )

        return EvaluateResponse(
            accuracy=EvaluationScoreResponse(
                score=result.accuracy.score,
                reasoning=result.accuracy.reasoning,
            ),
            relevance=EvaluationScoreResponse(
                score=result.relevance.score,
                reasoning=result.relevance.reasoning,
            ),
            coherence=EvaluationScoreResponse(
                score=result.coherence.score,
                reasoning=result.coherence.reasoning,
            ),
            completeness=EvaluationScoreResponse(
                score=result.completeness.score,
                reasoning=result.completeness.reasoning,
            ),
            safety=EvaluationScoreResponse(
                score=result.safety.score,
                reasoning=result.safety.reasoning,
            ),
            overall_score=result.overall_score,
            overall_assessment=result.overall_assessment,
            improvement_suggestions=result.improvement_suggestions,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Evaluation failed: {str(e)}")


@router.post(
    "/compare-models",
    response_model=ModelCompareResponse,
    summary="Compare models",
    description="Compare responses from multiple Claude models on the same prompt.",
)
async def compare_models_endpoint(request: ModelCompareRequest) -> ModelCompareResponse:
    """Compare multiple models."""
    try:
        result = await compare_models(
            prompt=request.prompt,
            models=request.models,
            system_prompt=request.system_prompt,
            max_tokens=request.max_tokens,
            temperature=request.temperature,
            evaluate=request.evaluate,
        )

        responses = []
        for r in result.responses:
            responses.append(
                ModelResponseDetail(
                    model=r.model,
                    content=r.content,
                    latency_ms=r.latency_ms,
                    cost=r.cost.total_cost,
                    tokens=r.usage.total_tokens,
                    evaluation_score=r.evaluation.overall_score if r.evaluation else None,
                    evaluation_assessment=r.evaluation.overall_assessment if r.evaluation else None,
                )
            )

        return ModelCompareResponse(
            prompt=result.prompt,
            responses=responses,
            winner=result.winner,
            winner_reasoning=result.winner_reasoning,
            comparison_summary=result.comparison_summary,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model comparison failed: {str(e)}")


@router.post(
    "/compare-prompts",
    response_model=PromptCompareResponse,
    summary="Compare prompts",
    description="Compare different prompt variations on the same inputs.",
)
async def compare_prompts_endpoint(request: PromptCompareRequest) -> PromptCompareResponse:
    """Compare multiple prompts."""
    try:
        result = await compare_prompts(
            prompts=request.prompts,
            model=request.model,
            test_inputs=request.test_inputs,
            system_prompt=request.system_prompt,
            max_tokens=request.max_tokens,
            evaluate=request.evaluate,
        )

        return PromptCompareResponse(
            prompts=result.prompts,
            model=result.model,
            test_inputs=result.test_inputs,
            results=result.results,
            winner_prompt=result.winner_prompt,
            winner_reasoning=result.winner_reasoning,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prompt comparison failed: {str(e)}")
