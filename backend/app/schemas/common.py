"""Common response schemas shared across endpoints."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, Field


class HealthResponse(BaseModel):
    status: str = "ok"
    service: str
    version: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class EmptyState(BaseModel):
    """Returned instead of fabricated data when nothing is available."""

    empty: bool = True
    message: str
    hint: str | None = None


class DatasetMetadata(BaseModel):
    """Metadata describing a dataset file known to the registry."""

    name: str
    path: str
    kind: str  # "raw" | "processed" | "transactions"
    size_bytes: int
    modified_at: datetime
    is_synthetic: bool = False
    description: str = ""


class OverviewStats(BaseModel):
    """Aggregated statistics across available datasets."""

    total_datasets: int
    datasets: list[DatasetMetadata]
    empty_state: EmptyState | None = None


class AssociationRule(BaseModel):
    """A single association rule (co-occurrence pattern, not causation)."""

    antecedents: list[str]
    consequents: list[str]
    support: float
    confidence: float
    lift: float
    algorithm: str = "apriori"  # "apriori" | "fpgrowth"
    dataset: str
    experiment_id: str
    is_synthetic: bool = False


class AssociationRulesResponse(BaseModel):
    rules: list[AssociationRule]
    total: int
    empty_state: EmptyState | None = None


class ExperimentRecord(BaseModel):
    """Metadata and results pointer for a stored experiment."""

    experiment_id: str
    name: str
    algorithm: str
    dataset: str
    status: str  # "completed" | "failed" | "pending"
    created_at: datetime
    metrics: dict[str, Any] = Field(default_factory=dict)
    is_synthetic: bool = False


class ExperimentDetail(ExperimentRecord):
    parameters: dict[str, Any] = Field(default_factory=dict)
    results: dict[str, Any] = Field(default_factory=dict)
