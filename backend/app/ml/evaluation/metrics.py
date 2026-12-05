"""Evaluation metrics for experiment reporting."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.metrics import accuracy_score, classification_report, f1_score


def evaluate_predictions(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    average: str = "weighted",
) -> dict[str, Any]:
    """Compute classification metrics on labelled evaluation data only."""
    labelled = y_true != -1
    if not labelled.any():
        return {"error": "no labelled samples in evaluation set"}
    yt, yp = y_true[labelled], y_pred[labelled]
    return {
        "accuracy": float(accuracy_score(yt, yp)),
        "f1_weighted": float(f1_score(yt, yp, average=average, zero_division=0)),
        "n_evaluated": int(labelled.sum()),
        "report": classification_report(yt, yp, output_dict=True, zero_division=0),
    }
