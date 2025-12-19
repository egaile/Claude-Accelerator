"""Application configuration using Pydantic Settings."""

from enum import Enum
from functools import lru_cache
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Environment(str, Enum):
    """Application environment."""

    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class LogLevel(str, Enum):
    """Logging levels."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # Application
    app_name: str = "Claude Partner Accelerator"
    app_env: Environment = Environment.DEVELOPMENT
    log_level: LogLevel = LogLevel.INFO
    debug: bool = False

    # API Server
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    api_workers: int = 1
    api_reload: bool = True

    # Dashboard
    dashboard_port: int = 8501

    # API Keys - at least one required for production
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")

    # AWS (for Bedrock)
    aws_access_key_id: Optional[str] = None
    aws_secret_access_key: Optional[str] = None
    aws_region: str = "us-east-1"

    # GCP (for Vertex AI)
    google_application_credentials: Optional[str] = None
    gcp_project_id: Optional[str] = None

    # Database
    database_url: str = Field(
        default="sqlite:///./accelerator.db",
        description="Database connection URL (PostgreSQL or SQLite)",
    )

    # Redis (optional caching)
    redis_url: Optional[str] = None

    # Feature Flags
    enable_caching: bool = False
    enable_usage_tracking: bool = True

    # Model Defaults
    default_model: str = "claude-sonnet-4-20250514"
    default_max_tokens: int = 1024
    default_temperature: float = 1.0

    # Routing Configuration
    routing_haiku_threshold: float = 0.3
    routing_sonnet_threshold: float = 0.7

    @field_validator("app_env", mode="before")
    @classmethod
    def validate_environment(cls, v: str) -> Environment:
        """Validate and convert environment string to enum."""
        if isinstance(v, Environment):
            return v
        return Environment(v.lower())

    @field_validator("log_level", mode="before")
    @classmethod
    def validate_log_level(cls, v: str) -> LogLevel:
        """Validate and convert log level string to enum."""
        if isinstance(v, LogLevel):
            return v
        return LogLevel(v.upper())

    @property
    def is_development(self) -> bool:
        """Check if running in development mode."""
        return self.app_env == Environment.DEVELOPMENT

    @property
    def is_production(self) -> bool:
        """Check if running in production mode."""
        return self.app_env == Environment.PRODUCTION

    @property
    def has_anthropic_key(self) -> bool:
        """Check if Anthropic API key is configured."""
        return self.anthropic_api_key is not None and len(self.anthropic_api_key) > 0

    @property
    def has_aws_credentials(self) -> bool:
        """Check if AWS credentials are configured."""
        return (
            self.aws_access_key_id is not None
            and self.aws_secret_access_key is not None
            and len(self.aws_access_key_id) > 0
            and len(self.aws_secret_access_key) > 0
        )

    @property
    def has_gcp_credentials(self) -> bool:
        """Check if GCP credentials are configured."""
        return (
            self.google_application_credentials is not None
            and self.gcp_project_id is not None
            and len(self.google_application_credentials) > 0
            and len(self.gcp_project_id) > 0
        )

    @property
    def has_any_api_key(self) -> bool:
        """Check if any API key is configured."""
        return self.has_anthropic_key or self.has_aws_credentials or self.has_gcp_credentials

    @property
    def has_redis(self) -> bool:
        """Check if Redis is configured."""
        return self.redis_url is not None and len(self.redis_url) > 0


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()
