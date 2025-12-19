"""API routes for usage tracking and cost visibility."""

from datetime import datetime, timedelta
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from src.db.models import get_db, init_db
from src.db.repository import UsageRepository

router = APIRouter(prefix="/v1/usage", tags=["usage"])


class UsageSummaryItem(BaseModel):
    """Single day/period usage summary."""

    date: str
    request_count: int
    total_input_tokens: int
    total_output_tokens: int
    total_cost: float
    avg_latency_ms: int


class UsageSummaryResponse(BaseModel):
    """Response for usage summary endpoint."""

    period_start: datetime
    period_end: datetime
    total_requests: int
    total_cost: float
    daily_breakdown: list[UsageSummaryItem]


class CostBreakdownItem(BaseModel):
    """Single category cost breakdown."""

    category: str
    request_count: int
    total_cost: float
    total_input_tokens: int
    total_output_tokens: int
    percentage: float = 0.0


class CostBreakdownResponse(BaseModel):
    """Response for cost breakdown endpoint."""

    period_start: datetime
    period_end: datetime
    breakdown_by: str
    total_cost: float
    items: list[CostBreakdownItem]


class ModelDistributionResponse(BaseModel):
    """Response for model distribution endpoint."""

    period_start: datetime
    period_end: datetime
    distribution: dict[str, int]
    total_requests: int


# Initialize database on startup
@router.on_event("startup")
async def startup():
    """Initialize database tables."""
    init_db()


@router.get(
    "/summary",
    response_model=UsageSummaryResponse,
    summary="Get usage summary",
    description="Returns usage summary for a time period, grouped by day.",
)
async def get_usage_summary(
    days: int = Query(default=7, ge=1, le=90, description="Number of days to look back"),
    db: Session = Depends(get_db),
) -> UsageSummaryResponse:
    """Get usage summary for the specified period."""
    try:
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        repo = UsageRepository(db)
        summary = repo.get_summary(start_date, end_date)

        total_requests = sum(item["request_count"] for item in summary)
        total_cost = sum(item["total_cost"] for item in summary)

        return UsageSummaryResponse(
            period_start=start_date,
            period_end=end_date,
            total_requests=total_requests,
            total_cost=round(total_cost, 4),
            daily_breakdown=[
                UsageSummaryItem(
                    date=str(item["date"]),
                    request_count=item["request_count"],
                    total_input_tokens=item["total_input_tokens"],
                    total_output_tokens=item["total_output_tokens"],
                    total_cost=item["total_cost"],
                    avg_latency_ms=item["avg_latency_ms"],
                )
                for item in summary
            ],
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get usage summary: {str(e)}")


@router.get(
    "/costs",
    response_model=CostBreakdownResponse,
    summary="Get cost breakdown",
    description="Returns cost breakdown by model, task type, or template.",
)
async def get_cost_breakdown(
    days: int = Query(default=7, ge=1, le=90, description="Number of days to look back"),
    breakdown_by: str = Query(
        default="model",
        description="Group costs by: model, task_type, or template",
    ),
    db: Session = Depends(get_db),
) -> CostBreakdownResponse:
    """Get cost breakdown for the specified period."""
    try:
        if breakdown_by not in ["model", "task_type", "template"]:
            raise HTTPException(
                status_code=400,
                detail="breakdown_by must be one of: model, task_type, template",
            )

        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        repo = UsageRepository(db)
        breakdown = repo.get_cost_breakdown(start_date, end_date, breakdown_by)

        total_cost = sum(item["total_cost"] for item in breakdown)

        items = []
        for item in breakdown:
            percentage = (item["total_cost"] / total_cost * 100) if total_cost > 0 else 0
            items.append(
                CostBreakdownItem(
                    category=item["category"],
                    request_count=item["request_count"],
                    total_cost=item["total_cost"],
                    total_input_tokens=item["total_input_tokens"],
                    total_output_tokens=item["total_output_tokens"],
                    percentage=round(percentage, 1),
                )
            )

        return CostBreakdownResponse(
            period_start=start_date,
            period_end=end_date,
            breakdown_by=breakdown_by,
            total_cost=round(total_cost, 4),
            items=items,
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get cost breakdown: {str(e)}")


@router.get(
    "/models",
    response_model=ModelDistributionResponse,
    summary="Get model distribution",
    description="Returns request count distribution across models.",
)
async def get_model_distribution(
    days: int = Query(default=7, ge=1, le=90, description="Number of days to look back"),
    db: Session = Depends(get_db),
) -> ModelDistributionResponse:
    """Get model usage distribution."""
    try:
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        repo = UsageRepository(db)
        distribution = repo.get_model_distribution(start_date, end_date)
        total_requests = sum(distribution.values())

        return ModelDistributionResponse(
            period_start=start_date,
            period_end=end_date,
            distribution=distribution,
            total_requests=total_requests,
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get model distribution: {str(e)}")


@router.get(
    "/total-cost",
    summary="Get total cost",
    description="Returns total cost for a time period.",
)
async def get_total_cost(
    days: int = Query(default=30, ge=1, le=365, description="Number of days to look back"),
    db: Session = Depends(get_db),
) -> dict:
    """Get total cost for the specified period."""
    try:
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)

        repo = UsageRepository(db)
        total = repo.get_total_cost(start_date, end_date)

        # Project monthly cost
        daily_avg = total / days if days > 0 else 0
        monthly_projection = daily_avg * 30

        return {
            "period_start": start_date.isoformat(),
            "period_end": end_date.isoformat(),
            "total_cost": total,
            "daily_average": round(daily_avg, 4),
            "monthly_projection": round(monthly_projection, 2),
            "currency": "USD",
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to get total cost: {str(e)}")
