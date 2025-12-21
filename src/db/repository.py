"""Data access repository for database operations."""

from __future__ import annotations

import json
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional

from sqlalchemy import func
from sqlalchemy.orm import Session

from src.core.models import TaskType, UsageRecord
from src.db.models import EvaluationResultDB, TemplateDB, UsageRecordDB


class UsageRepository:
    """Repository for usage record operations."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, record: UsageRecord) -> UsageRecordDB:
        """Create a new usage record."""
        db_record = UsageRecordDB(
            request_id=record.request_id or str(uuid.uuid4()),
            timestamp=record.timestamp,
            model=record.model,
            task_type=record.task_type.value if record.task_type else None,
            template_id=record.template_id,
            input_tokens=record.input_tokens,
            output_tokens=record.output_tokens,
            latency_ms=record.latency_ms,
            time_to_first_token_ms=record.time_to_first_token_ms,
            input_cost=record.input_cost,
            output_cost=record.output_cost,
            total_cost=record.total_cost,
            router_decision=record.router_decision,
            complexity_score=record.complexity_score,
            quality_score=record.quality_score,
        )
        self.db.add(db_record)
        self.db.commit()
        self.db.refresh(db_record)
        return db_record

    def get_by_request_id(self, request_id: str) -> Optional[UsageRecordDB]:
        """Get a usage record by request ID."""
        return self.db.query(UsageRecordDB).filter(
            UsageRecordDB.request_id == request_id
        ).first()

    def get_recent(
        self,
        limit: int = 100,
        model: Optional[str] = None,
        task_type: Optional[str] = None,
    ) -> list[UsageRecordDB]:
        """Get recent usage records."""
        query = self.db.query(UsageRecordDB)

        if model:
            query = query.filter(UsageRecordDB.model == model)
        if task_type:
            query = query.filter(UsageRecordDB.task_type == task_type)

        return query.order_by(UsageRecordDB.timestamp.desc()).limit(limit).all()

    def get_summary(
        self,
        start_date: datetime,
        end_date: datetime,
        group_by: str = "day",
    ) -> list[dict[str, Any]]:
        """Get usage summary grouped by time period."""
        query = self.db.query(
            func.date(UsageRecordDB.timestamp).label("date"),
            func.count(UsageRecordDB.id).label("request_count"),
            func.sum(UsageRecordDB.input_tokens).label("total_input_tokens"),
            func.sum(UsageRecordDB.output_tokens).label("total_output_tokens"),
            func.sum(UsageRecordDB.total_cost).label("total_cost"),
            func.avg(UsageRecordDB.latency_ms).label("avg_latency_ms"),
        ).filter(
            UsageRecordDB.timestamp >= start_date,
            UsageRecordDB.timestamp <= end_date,
        ).group_by(
            func.date(UsageRecordDB.timestamp)
        ).order_by(
            func.date(UsageRecordDB.timestamp)
        )

        results = []
        for row in query.all():
            results.append({
                "date": row.date,
                "request_count": row.request_count,
                "total_input_tokens": row.total_input_tokens or 0,
                "total_output_tokens": row.total_output_tokens or 0,
                "total_cost": round(row.total_cost or 0, 4),
                "avg_latency_ms": int(row.avg_latency_ms or 0),
            })
        return results

    def get_cost_breakdown(
        self,
        start_date: datetime,
        end_date: datetime,
        breakdown_by: str = "model",
    ) -> list[dict[str, Any]]:
        """Get cost breakdown by model, task_type, or template."""
        # Whitelist allowed values to prevent injection
        allowed_breakdowns = {"model", "task_type", "template"}
        if breakdown_by not in allowed_breakdowns:
            raise ValueError(f"Invalid breakdown_by: {breakdown_by}. Must be one of {allowed_breakdowns}")

        if breakdown_by == "model":
            group_column = UsageRecordDB.model
        elif breakdown_by == "task_type":
            group_column = UsageRecordDB.task_type
        else:  # template
            group_column = UsageRecordDB.template_id

        query = self.db.query(
            group_column.label("category"),
            func.count(UsageRecordDB.id).label("request_count"),
            func.sum(UsageRecordDB.total_cost).label("total_cost"),
            func.sum(UsageRecordDB.input_tokens).label("total_input_tokens"),
            func.sum(UsageRecordDB.output_tokens).label("total_output_tokens"),
        ).filter(
            UsageRecordDB.timestamp >= start_date,
            UsageRecordDB.timestamp <= end_date,
        ).group_by(
            group_column
        ).order_by(
            func.sum(UsageRecordDB.total_cost).desc()
        )

        results = []
        for row in query.all():
            results.append({
                "category": row.category or "unknown",
                "request_count": row.request_count,
                "total_cost": round(row.total_cost or 0, 4),
                "total_input_tokens": row.total_input_tokens or 0,
                "total_output_tokens": row.total_output_tokens or 0,
            })
        return results

    def get_model_distribution(
        self,
        start_date: datetime,
        end_date: datetime,
    ) -> dict[str, int]:
        """Get request count distribution by model."""
        query = self.db.query(
            UsageRecordDB.model,
            func.count(UsageRecordDB.id).label("count"),
        ).filter(
            UsageRecordDB.timestamp >= start_date,
            UsageRecordDB.timestamp <= end_date,
        ).group_by(
            UsageRecordDB.model
        )

        return {row.model: row.count for row in query.all()}

    def get_total_cost(
        self,
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None,
    ) -> float:
        """Get total cost for a period."""
        query = self.db.query(func.sum(UsageRecordDB.total_cost))

        if start_date:
            query = query.filter(UsageRecordDB.timestamp >= start_date)
        if end_date:
            query = query.filter(UsageRecordDB.timestamp <= end_date)

        result = query.scalar()
        return round(result or 0, 4)


class TemplateRepository:
    """Repository for custom template operations."""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        template_id: str,
        name: str,
        category: str,
        system_prompt: str,
        user_prompt: str,
        recommended_model: str = "claude-sonnet-4-20250514",
        description: Optional[str] = None,
        parameters: Optional[list[dict]] = None,
        example_usage: Optional[dict] = None,
        author: Optional[str] = None,
    ) -> TemplateDB:
        """Create a new custom template."""
        db_template = TemplateDB(
            template_id=template_id,
            name=name,
            description=description,
            category=category,
            recommended_model=recommended_model,
            author=author,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            parameters_json=json.dumps(parameters) if parameters else None,
            example_usage_json=json.dumps(example_usage) if example_usage else None,
        )
        self.db.add(db_template)
        self.db.commit()
        self.db.refresh(db_template)
        return db_template

    def get_by_id(self, template_id: str) -> Optional[TemplateDB]:
        """Get a template by ID."""
        return self.db.query(TemplateDB).filter(
            TemplateDB.template_id == template_id,
            TemplateDB.is_active == 1,
        ).first()

    def list_all(self, category: Optional[str] = None) -> list[TemplateDB]:
        """List all active templates."""
        query = self.db.query(TemplateDB).filter(TemplateDB.is_active == 1)

        if category:
            query = query.filter(TemplateDB.category == category)

        return query.order_by(TemplateDB.name).all()

    def update(
        self,
        template_id: str,
        **kwargs,
    ) -> Optional[TemplateDB]:
        """Update a template."""
        template = self.get_by_id(template_id)
        if not template:
            return None

        for key, value in kwargs.items():
            if hasattr(template, key):
                if key in ["parameters", "example_usage"] and value is not None:
                    setattr(template, f"{key}_json", json.dumps(value))
                else:
                    setattr(template, key, value)

        self.db.commit()
        self.db.refresh(template)
        return template

    def delete(self, template_id: str) -> bool:
        """Soft delete a template."""
        template = self.get_by_id(template_id)
        if not template:
            return False

        template.is_active = 0
        self.db.commit()
        return True


class EvaluationRepository:
    """Repository for evaluation result operations."""

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        evaluation_type: str,
        results: dict[str, Any],
        models_compared: Optional[list[str]] = None,
        prompts_compared: Optional[list[str]] = None,
        winner: Optional[str] = None,
        score_difference: Optional[float] = None,
        user_id: Optional[str] = None,
    ) -> EvaluationResultDB:
        """Create a new evaluation result."""
        db_eval = EvaluationResultDB(
            evaluation_id=str(uuid.uuid4()),
            evaluation_type=evaluation_type,
            models_compared=json.dumps(models_compared) if models_compared else None,
            prompts_compared=json.dumps(prompts_compared) if prompts_compared else None,
            results_json=json.dumps(results),
            winner=winner,
            score_difference=score_difference,
            user_id=user_id,
        )
        self.db.add(db_eval)
        self.db.commit()
        self.db.refresh(db_eval)
        return db_eval

    def get_by_id(self, evaluation_id: str) -> Optional[EvaluationResultDB]:
        """Get an evaluation by ID."""
        return self.db.query(EvaluationResultDB).filter(
            EvaluationResultDB.evaluation_id == evaluation_id
        ).first()

    def get_recent(self, limit: int = 20) -> list[EvaluationResultDB]:
        """Get recent evaluations."""
        return self.db.query(EvaluationResultDB).order_by(
            EvaluationResultDB.timestamp.desc()
        ).limit(limit).all()
