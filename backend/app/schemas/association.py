"""Schemas for the approved association-mining research results."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field

ChipId = Literal["isac_v1", "isac_v2", "alex"]


class ChipDatasetStats(BaseModel):
    """Verified dataset statistics for one chip panel (no patient-level data)."""

    chip: str
    patients: int
    panel_allergens: int
    positive_measurements: int
    unknown_or_missing_cells: int
    complete_case_patients: int
    incomplete_case_patients: int
    transactions_used: int
    empty_transactions: int
    mean_items_per_transaction: float
    median_items_per_transaction: float
    max_items_per_transaction: int
    positivity_threshold: float
    unit: str


class ChipsResponse(BaseModel):
    chips: dict[str, ChipDatasetStats]
    empty_state: dict[str, Any] | None = None


class AlgorithmComparisonRow(BaseModel):
    """Apriori vs FP-Growth comparison for one chip/configuration."""

    chip: str
    algorithm: str
    min_support: float
    max_len: int
    n_itemsets: int | None = None
    n_rules: int | None = None
    time_s: float | None = None
    n_transactions: int | None = None


class ComparisonResponse(BaseModel):
    itemsets: list[AlgorithmComparisonRow]
    rules: list[dict[str, Any]]


class ChipResultSummary(BaseModel):
    """Selected final configuration and rule counts for one chip."""

    chip: str
    min_support: float
    min_confidence: float
    max_len: int
    n_final_rules: int
    n_curated_rules: int
    mean_lift: float | None = None
    median_lift: float | None = None
    min_support_count: int | None = None


class AssociationSummaryResponse(BaseModel):
    chips: dict[str, ChipResultSummary]
    disclaimer: str


class MinedRule(BaseModel):
    """A single association rule (co-occurrence pattern, not causation)."""

    rule_id: str
    chip: str
    antecedents: list[str]
    consequents: list[str]
    antecedents_named: str | None = None
    consequents_named: str | None = None
    support: float
    confidence: float
    lift: float
    leverage: float | None = None
    conviction: float | None = None
    support_count: int
    scope: Literal["curated", "full"] = "curated"


class RulesResponse(BaseModel):
    rules: list[MinedRule]
    total: int
    limit: int
    offset: int
    empty_state: dict[str, Any] | None = None


class RuleDetailResponse(BaseModel):
    rule: MinedRule
    metrics: dict[str, float | int | None] = Field(default_factory=dict)
