"""Label Propagation and Label Spreading wrappers (scikit-learn)."""

from __future__ import annotations

from typing import Any

import numpy as np
from sklearn.semi_supervised import LabelPropagation, LabelSpreading


def _resolve_gamma(X: np.ndarray, gamma: float | str | None) -> float:
    """Resolve gamma: 'scale'/None -> 1 / (n_features * X.var())."""
    if gamma is None or gamma == "scale":
        var = float(np.var(X))
        return 1.0 / (X.shape[1] * var) if var > 0 else 1.0
    return float(gamma)


def run_label_propagation(
    X: np.ndarray,
    y: np.ndarray,
    kernel: str = "rbf",
    gamma: float | str | None = "scale",
    max_iter: int = 30,
) -> dict[str, Any]:
    """Fit LabelPropagation on partially labelled data.

    ``y`` must use ``-1`` for unlabelled samples. Returns predictions and the
    fitted estimator for downstream evaluation.
    """
    model = LabelPropagation(
        kernel=kernel, gamma=_resolve_gamma(X, gamma), max_iter=max_iter
    )
    model.fit(X, y)
    return {"predictions": model.transduction_, "model": model}


def run_label_spreading(
    X: np.ndarray,
    y: np.ndarray,
    kernel: str = "rbf",
    gamma: float | str | None = "scale",
    alpha: float = 0.2,
    max_iter: int = 30,
) -> dict[str, Any]:
    """Fit LabelSpreading on partially labelled data.

    Same contract as :func:`run_label_propagation`.
    """
    model = LabelSpreading(
        kernel=kernel,
        gamma=_resolve_gamma(X, gamma),
        alpha=alpha,
        max_iter=max_iter,
    )
    model.fit(X, y)
    return {"predictions": model.transduction_, "model": model}
