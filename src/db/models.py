"""SQLAlchemy database models."""

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Column,
    DateTime,
    Enum,
    Float,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import declarative_base, sessionmaker

from src.config import get_settings
from src.core.models import TaskType

Base = declarative_base()


class UsageRecordDB(Base):
    """Database model for usage tracking."""

    __tablename__ = "usage_records"

    id = Column(Integer, primary_key=True, autoincrement=True)
    request_id = Column(String(64), unique=True, nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Model and task info
    model = Column(String(64), nullable=False, index=True)
    task_type = Column(String(32), nullable=True, index=True)
    template_id = Column(String(64), nullable=True, index=True)

    # Token counts
    input_tokens = Column(Integer, nullable=False, default=0)
    output_tokens = Column(Integer, nullable=False, default=0)

    # Performance
    latency_ms = Column(Integer, nullable=False, default=0)
    time_to_first_token_ms = Column(Integer, nullable=True)

    # Cost
    input_cost = Column(Float, nullable=False, default=0.0)
    output_cost = Column(Float, nullable=False, default=0.0)
    total_cost = Column(Float, nullable=False, default=0.0)

    # Routing
    router_decision = Column(Text, nullable=True)
    complexity_score = Column(Float, nullable=True)

    # Quality (if evaluated)
    quality_score = Column(Float, nullable=True)

    # Request metadata
    user_id = Column(String(64), nullable=True, index=True)
    session_id = Column(String(64), nullable=True)

    def __repr__(self) -> str:
        return f"<UsageRecord(id={self.id}, model={self.model}, cost={self.total_cost})>"


class TemplateDB(Base):
    """Database model for custom templates (beyond YAML files)."""

    __tablename__ = "templates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    template_id = Column(String(64), unique=True, nullable=False, index=True)
    name = Column(String(128), nullable=False)
    description = Column(Text, nullable=True)
    category = Column(String(32), nullable=False, index=True)
    recommended_model = Column(String(64), nullable=False)
    version = Column(String(16), default="1.0")
    author = Column(String(128), nullable=True)

    # Template content
    system_prompt = Column(Text, nullable=False)
    user_prompt = Column(Text, nullable=False)
    parameters_json = Column(Text, nullable=True)  # JSON string of parameters
    example_usage_json = Column(Text, nullable=True)  # JSON string

    # Metadata
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active = Column(Integer, default=1)  # SQLite doesn't have native boolean

    def __repr__(self) -> str:
        return f"<Template(id={self.template_id}, name={self.name})>"


class EvaluationResultDB(Base):
    """Database model for evaluation results."""

    __tablename__ = "evaluation_results"

    id = Column(Integer, primary_key=True, autoincrement=True)
    evaluation_id = Column(String(64), unique=True, nullable=False, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow, index=True)

    # Evaluation type
    evaluation_type = Column(String(32), nullable=False)  # model_comparison, prompt_comparison

    # Models/prompts compared
    models_compared = Column(Text, nullable=True)  # JSON array
    prompts_compared = Column(Text, nullable=True)  # JSON array

    # Results
    results_json = Column(Text, nullable=False)  # Full results as JSON

    # Summary metrics
    winner = Column(String(64), nullable=True)
    score_difference = Column(Float, nullable=True)

    # Metadata
    user_id = Column(String(64), nullable=True)

    def __repr__(self) -> str:
        return f"<EvaluationResult(id={self.evaluation_id}, type={self.evaluation_type})>"


# Database engine and session management
_engine = None
_SessionLocal = None


def get_engine():
    """Get or create database engine with connection pooling."""
    global _engine
    if _engine is None:
        settings = get_settings()
        is_sqlite = "sqlite" in settings.database_url

        # Configure connection pooling for non-SQLite databases
        pool_kwargs = {}
        if not is_sqlite:
            pool_kwargs = {
                "pool_size": 20,
                "max_overflow": 10,
                "pool_pre_ping": True,  # Test connections before use
                "pool_recycle": 3600,  # Recycle connections after 1 hour
            }

        _engine = create_engine(
            settings.database_url,
            echo=settings.debug,
            connect_args={"check_same_thread": False} if is_sqlite else {},
            **pool_kwargs,
        )
    return _engine


def get_session_local():
    """Get session factory."""
    global _SessionLocal
    if _SessionLocal is None:
        _SessionLocal = sessionmaker(
            autocommit=False,
            autoflush=False,
            bind=get_engine(),
        )
    return _SessionLocal


def init_db():
    """Initialize database tables."""
    engine = get_engine()
    Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency for getting database session."""
    SessionLocal = get_session_local()
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
