"""Claude Partner Accelerator - FastAPI Application."""

import logging
import time
import uuid
from contextlib import asynccontextmanager
from typing import Callable

import structlog
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from src.api.routes import completion, evaluation, files, health, routing, templates, usage
from src.config import get_settings
from src.db.models import init_db

# Configure structured logging
structlog.configure(
    processors=[
        structlog.stdlib.filter_by_level,
        structlog.stdlib.add_logger_name,
        structlog.stdlib.add_log_level,
        structlog.stdlib.PositionalArgumentsFormatter(),
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        structlog.processors.UnicodeDecoder(),
        structlog.processors.JSONRenderer(),
    ],
    wrapper_class=structlog.stdlib.BoundLogger,
    context_class=dict,
    logger_factory=structlog.stdlib.LoggerFactory(),
    cache_logger_on_first_use=True,
)

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    settings = get_settings()

    # Startup
    logger.info(
        "Starting Claude Partner Accelerator",
        environment=settings.app_env.value,
        debug=settings.debug,
    )

    # Validate configuration
    if not settings.has_any_api_key:
        logger.warning(
            "No API keys configured. Set ANTHROPIC_API_KEY, AWS credentials, or GCP credentials."
        )

    # Initialize database
    try:
        init_db()
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error("Failed to initialize database", error=str(e))

    yield

    # Shutdown
    logger.info("Shutting down Claude Partner Accelerator")


def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    settings = get_settings()

    app = FastAPI(
        title="Claude Partner Accelerator",
        description="""
        An open-source AI toolkit that provides:
        - **Intelligent Model Routing** - Automatically select the optimal Claude model based on task complexity
        - **Pre-built Prompt Templates** - Production-ready templates for common enterprise use cases
        - **Cost and Performance Visibility** - Track usage, costs, and optimize spend
        - **Evaluation Harness** - Compare outputs across models and prompt variations

        ## Quick Start

        1. Use `/v1/route` to get model recommendations for your prompt
        2. Use `/v1/complete` for completions with automatic routing
        3. Use `/v1/templates` to explore and execute prompt templates

        ## Models

        The router selects from three Claude model tiers:
        - **Haiku** - Fast and cost-effective for simple tasks
        - **Sonnet** - Balanced performance for most tasks
        - **Opus** - Highest quality for complex reasoning
        """,
        version="0.1.0",
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=lifespan,
    )

    # CORS middleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # Configure appropriately for production
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Request logging middleware
    @app.middleware("http")
    async def log_requests(request: Request, call_next: Callable) -> Response:
        """Log all requests with timing."""
        start_time = time.perf_counter()

        # Generate request ID (use provided or generate UUID)
        request_id = request.headers.get("X-Request-ID") or str(uuid.uuid4())

        # Log request
        logger.info(
            "Request started",
            request_id=request_id,
            method=request.method,
            path=request.url.path,
        )

        try:
            response = await call_next(request)

            # Calculate duration
            duration_ms = int((time.perf_counter() - start_time) * 1000)

            # Log response
            logger.info(
                "Request completed",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                status_code=response.status_code,
                duration_ms=duration_ms,
            )

            # Add headers
            response.headers["X-Request-ID"] = request_id
            response.headers["X-Response-Time"] = f"{duration_ms}ms"

            return response

        except Exception as e:
            duration_ms = int((time.perf_counter() - start_time) * 1000)
            logger.error(
                "Request failed",
                request_id=request_id,
                method=request.method,
                path=request.url.path,
                duration_ms=duration_ms,
                error=str(e),
            )
            raise

    # Exception handlers
    @app.exception_handler(ValueError)
    async def value_error_handler(request: Request, exc: ValueError) -> JSONResponse:
        """Handle validation errors."""
        return JSONResponse(
            status_code=400,
            content={"detail": str(exc)},
        )

    @app.exception_handler(Exception)
    async def general_exception_handler(request: Request, exc: Exception) -> JSONResponse:
        """Handle unexpected errors."""
        logger.exception("Unexpected error", error=str(exc))
        return JSONResponse(
            status_code=500,
            content={"detail": "An unexpected error occurred"},
        )

    # Include routers
    app.include_router(health.router)
    app.include_router(routing.router)
    app.include_router(completion.router)
    app.include_router(templates.router)
    app.include_router(usage.router)
    app.include_router(evaluation.router)
    app.include_router(files.router)

    return app


# Create app instance
app = create_app()


def cli() -> None:
    """CLI entry point for running the server."""
    import uvicorn

    settings = get_settings()

    uvicorn.run(
        "src.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.api_reload,
        workers=settings.api_workers,
        log_level=settings.log_level.value.lower(),
    )


if __name__ == "__main__":
    cli()
