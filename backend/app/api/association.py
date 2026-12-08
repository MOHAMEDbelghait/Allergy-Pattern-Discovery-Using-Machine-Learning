"""Endpoints exposing the approved association-mining research results.

Serves only aggregated artifacts produced by Steps 10-11. No patient-level
data (including Patient_ID) is ever returned.
"""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, HTTPException, Query

from app.schemas.association import (
    AssociationSummaryResponse,
    ChipsResponse,
    ComparisonResponse,
    RuleDetailResponse,
    RulesResponse,
)
from app.services.association_results import (
    DISCLAIMER,
    get_chip_stats,
    get_comparison,
    get_experiment_metadata,
    get_rule_detail,
    get_summary,
    list_allergens,
    list_rules,
)
from app.schemas.common import EmptyState

router = APIRouter(tags=["association-results"])

ChipParam = Literal["isac_v1", "isac_v2", "alex"]
ScopeParam = Literal["curated", "full"]
SortParam = Literal["support_count", "support", "confidence", "lift", "leverage", "conviction"]


def _empty(message: str, hint: str | None = None) -> EmptyState:
    return EmptyState(empty=True, message=message, hint=hint)


@router.get("/chips", response_model=ChipsResponse)
def chips() -> ChipsResponse:
    """Per-chip dataset overview (patients, panel size, positivity counts)."""
    stats = get_chip_stats()
    if stats is None:
        return ChipsResponse(
            chips={},
            empty_state=_empty(
                "Dataset statistics artifact not found.",
                "Expected artifacts/final/dataset_stats.json.",
            ).model_dump(),
        )
    return ChipsResponse(chips=stats)


@router.get("/association/summary", response_model=AssociationSummaryResponse)
def association_summary() -> AssociationSummaryResponse:
    """Selected final configuration and rule counts per chip."""
    summary = get_summary()
    if summary is None:
        return AssociationSummaryResponse(chips={}, disclaimer=DISCLAIMER)
    return AssociationSummaryResponse(chips=summary, disclaimer=DISCLAIMER)


@router.get("/association/comparison", response_model=ComparisonResponse)
def association_comparison() -> ComparisonResponse:
    """Apriori vs FP-Growth itemset counts, rule counts and runtimes."""
    data = get_comparison()
    if data is None:
        return ComparisonResponse(itemsets=[], rules=[])
    return ComparisonResponse(**data)


@router.get("/association/metadata")
def association_metadata() -> dict:
    """Raw Step-10 experiment metadata rows (both algorithms)."""
    rows = get_experiment_metadata()
    if rows is None:
        raise HTTPException(status_code=404, detail="Experiment metadata artifact not found.")
    return {"rows": rows, "total": len(rows)}


@router.get("/association/allergens")
def association_allergens(chip: ChipParam | None = None) -> dict:
    """Allergen codes appearing in the curated rule shortlists."""
    return {"allergens": list_allergens(chip), "total": len(list_allergens(chip))}


@router.get("/association/rules", response_model=RulesResponse)
def association_rules(
    chip: ChipParam | None = Query(default=None),
    scope: ScopeParam = Query(default="curated"),
    min_confidence: float = Query(default=0.0, ge=0.0, le=1.0),
    min_support: float = Query(default=0.0, ge=0.0, le=1.0),
    min_lift: float = Query(default=0.0, ge=0.0),
    allergen: str | None = Query(default=None, max_length=100),
    sort: SortParam = Query(default="support_count"),
    limit: int = Query(default=100, ge=1, le=500),
    offset: int = Query(default=0, ge=0),
) -> RulesResponse:
    """Filtered association rules.

    ``scope=curated`` returns the hand-reviewed 20-rule shortlists;
    ``scope=full`` queries the complete final rule tables (cached parquet).
    """
    try:
        rules, total = list_rules(
            chip=chip,
            scope=scope,
            min_confidence=min_confidence,
            min_support=min_support,
            min_lift=min_lift,
            allergen=allergen,
            limit=limit,
            offset=offset,
            sort=sort,
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    return RulesResponse(rules=rules, total=total, limit=limit, offset=offset)


@router.get("/association/rules/detail", response_model=RuleDetailResponse)
def association_rule_detail(
    chip: ChipParam = Query(...),
    rule_id: str = Query(..., min_length=3, max_length=500),
    scope: ScopeParam = Query(default="curated"),
) -> RuleDetailResponse:
    """Full metrics for a single rule identified by ``rule_id``."""
    try:
        rule = get_rule_detail(chip, rule_id, scope=scope)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    if rule is None:
        raise HTTPException(
            status_code=404,
            detail=f"Rule not found for chip '{chip}' and scope '{scope}'.",
        )
    metrics = {
        "support": rule.support,
        "confidence": rule.confidence,
        "lift": rule.lift,
        "leverage": rule.leverage,
        "conviction": rule.conviction,
        "support_count": rule.support_count,
    }
    return RuleDetailResponse(rule=rule, metrics=metrics)
