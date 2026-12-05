"""Dataset and overview endpoints."""

from fastapi import APIRouter, Query

from app.schemas.common import AssociationRulesResponse, DatasetMetadata, OverviewStats
from app.services.dataset_registry import DatasetRegistry
from app.services.results_service import list_association_rules, list_experiments

router = APIRouter(tags=["datasets"])
registry = DatasetRegistry()


@router.get("/datasets", response_model=list[DatasetMetadata])
def datasets(
    kind: str | None = Query(default=None, pattern="^(raw|processed|transactions)$"),
) -> list[DatasetMetadata]:
    """List available dataset files with metadata (no row data)."""
    return registry.list_datasets(kind=kind)


@router.get("/overview", response_model=OverviewStats)
def overview() -> OverviewStats:
    """Aggregate statistics across all discovered datasets."""
    found = registry.list_datasets()
    if not found:
        return OverviewStats(
            total_datasets=0,
            datasets=[],
            empty_state=registry.empty_state(
                "No datasets found.",
                "Place CSV/Parquet files under data/raw, data/processed or "
                "data/transactions, or run the preprocessing pipeline.",
            ),
        )
    return OverviewStats(total_datasets=len(found), datasets=found)


@router.get("/association/rules", response_model=AssociationRulesResponse)
def association_rules() -> AssociationRulesResponse:
    """Association rules computed by persisted experiments.

    Returns an explicit empty state when no experiments have been run —
    results are never fabricated.
    """
    return list_association_rules()


@router.get("/experiments")
def experiments() -> dict:
    """Experiment metadata and results pointers."""
    records = list_experiments()
    return {"experiments": [r.model_dump(mode="json") for r in records], "total": len(records)}
