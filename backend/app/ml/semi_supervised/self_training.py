"""Self-training wrapper (scikit-learn SelfTrainingClassifier)."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.base import clone
from sklearn.semi_supervised import SelfTrainingClassifier
from sklearn.svm import SVC


def run_self_training(
    X: np.ndarray,
    y: np.ndarray,
    base_estimator: Any | None = None,
    threshold: float = 0.75,
    max_iter: int = 10,
    criterion: str = "threshold",
) -> dict[str, Any]:
    """Fit a SelfTrainingClassifier on partially labelled data.

    ``y`` must use ``-1`` for unlabelled samples. Defaults to an RBF SVC base
    estimator; pass a different estimator to experiment.
    """
    if base_estimator is None:
        base_estimator = SVC(probability=True, random_state=42)
    model = SelfTrainingClassifier(
        base_estimator=clone(base_estimator),
        threshold=threshold,
        max_iter=max_iter,
        criterion=criterion,
    )
    model.fit(X, y)
    return {"predictions": model.predict(X), "model": model}
