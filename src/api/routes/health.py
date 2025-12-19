"""Health check endpoint."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter
from pydantic import BaseModel, Field

from src.config import get_settings

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    """Health check response."""

    status: str = Field(description="Service status (healthy/unhealthy)")
    version: str = Field(description="API version")
    environment: str = Field(description="Deployment environment")
    timestamp: datetime = Field(description="Current server timestamp")
    checks: dict[str, bool] = Field(description="Individual component health checks")


class ReadinessResponse(BaseModel):
    """Readiness check response."""

    ready: bool = Field(description="Whether the service is ready to accept traffic")
    checks: dict[str, bool] = Field(description="Individual readiness checks")


@router.get(
    "/v1/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Returns the health status of the API and its components.",
)
async def health_check() -> HealthResponse:
    """Check API health status."""
    settings = get_settings()

    # Perform health checks
    checks = {
        "api": True,
        "anthropic_key_configured": settings.has_anthropic_key,
        "database_configured": bool(settings.database_url),
    }

    # Add optional checks
    if settings.redis_url:
        checks["redis_configured"] = True

    # Determine overall status
    # API is healthy if it's running (basic liveness)
    status = "healthy" if checks["api"] else "unhealthy"

    return HealthResponse(
        status=status,
        version="0.1.0",
        environment=settings.app_env.value,
        timestamp=datetime.utcnow(),
        checks=checks,
    )


@router.get(
    "/v1/ready",
    response_model=ReadinessResponse,
    summary="Readiness check",
    description="Returns whether the service is ready to accept traffic.",
)
async def readiness_check() -> ReadinessResponse:
    """Check if service is ready to accept traffic."""
    settings = get_settings()

    # Readiness requires API key to be configured
    checks = {
        "api_key_configured": settings.has_any_api_key,
        "database_accessible": True,  # TODO: Add actual DB check
    }

    ready = all(checks.values())

    return ReadinessResponse(
        ready=ready,
        checks=checks,
    )


@router.get(
    "/v1/live",
    summary="Liveness check",
    description="Simple liveness probe for container orchestration.",
)
async def liveness_check() -> dict[str, str]:
    """Simple liveness check."""
    return {"status": "ok"}
