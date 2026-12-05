"""Results service: reads persisted experiment outputs from artifacts/.

Experiments are stored as JSON files under ``experiments_dir``. If nothing
has been run yet, endpoints return a clear empty state rather than invented
results.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.core.config import get_settings
from app.schemas.common import (
    AssociationRule,
    AssociationRulesResponse,
    EmptyState,
    ExperimentDetail,
    ExperimentRecord,
)


def _experiments_dir() -> Path:
    return get_settings().experiments_dir


def _load_json(path: Path) -> dict[str, Any] | None:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return None


def list_experiments() -> list[ExperimentRecord]:
    """Return metadata for every persisted experiment (newest first)."""
    directory = _experiments_dir()
    records: list[ExperimentRecord] = []
    if not directory.is_dir():
        return records
    for path in sorted(directory.glob("*.json"), reverse=True):
        data = _load_json(path)
        if data is None:
            continue
        try:
            records.append(
                ExperimentRecord(
                    experiment_id=data.get("experiment_id", path.stem),
                    name=data.get("name", path.stem),
                    algorithm=data.get("algorithm", "unknown"),
                    dataset=data.get("dataset", "unknown"),
                    status=data.get("status", "unknown"),
                    created_at=data.get("created_at"),
                    metrics=data.get("metrics", {}),
                    is_synthetic=bool(data.get("is_synthetic", False)),
                )
            )
        except Exception:  # malformed record — skip rather than fabricate
            continue
    return records


def get_experiment(experiment_id: str) -> ExperimentDetail | None:
    path = _experiments_dir() / f"{experiment_id}.json"
    if not path.is_file():
        return None
    data = _load_json(path)
    if data is None:
        return None
    return ExperimentDetail(**data)


def list_association_rules() -> AssociationRulesResponse:
    """Collect association rules from persisted experiments."""
    rules: list[AssociationRule] = []
    for record in list_experiments():
        detail = get_experiment(record.experiment_id)
        if detail is None:
            continue
        for rule in detail.results.get("rules", []):
            rules.append(
                AssociationRule(
                    antecedents=rule.get("antecedents", []),
                    consequents=rule.get("consequents", []),
                    support=float(rule.get("support", 0.0)),
                    confidence=float(rule.get("confidence", 0.0)),
                    lift=float(rule.get("lift", 0.0)),
                    algorithm=rule.get("algorithm", record.algorithm),
                    dataset=record.dataset,
                    experiment_id=record.experiment_id,
                    is_synthetic=record.is_synthetic,
                )
            )
    if not rules:
        return AssociationRulesResponse(
            rules=[],
            total=0,
            empty_state=EmptyState(
                message="No association rules have been computed yet.",
                hint="Run an association mining experiment on a loaded dataset.",
            ),
        )
    return AssociationRulesResponse(rules=rules, total=len(rules))
