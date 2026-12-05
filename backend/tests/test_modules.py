"""Core module tests: registry, transaction building, ML wrappers."""

import numpy as np
import pandas as pd
import pytest

from app.preprocessing.transactions import build_transactions, item_frequencies
from app.services.dataset_registry import DatasetRegistry


def test_registry_discovers_synthetic_fixture():
    registry = DatasetRegistry()
    datasets = registry.list_datasets(kind="raw")
    names = [d.name for d in datasets]
    assert "synthetic_allergy_panel" in names


def test_load_dataframe():
    registry = DatasetRegistry()
    df = registry.load_dataframe("synthetic_allergy_panel", kind="raw")
    assert {"sample_id", "allergen", "result"} <= set(df.columns)
    assert len(df) > 0


def test_build_transactions_one_hot():
    df = pd.DataFrame(
        {
            "tx": ["a", "a", "b", "b"],
            "item": ["x", "y", "y", "z"],
        }
    )
    wide = build_transactions(df, item_column="item", transaction_column="tx")
    assert wide.loc["a", "x"] and wide.loc["a", "y"]
    assert not wide.loc["b", "x"]
    freq = item_frequencies(wide)
    assert freq.loc["y", "support"] == pytest.approx(1.0)


def test_apriori_on_tiny_transactions():
    from app.ml.association.apriori import mine_apriori_rules

    tx = pd.DataFrame(
        {
            "A": [True, True, True, False],
            "B": [True, True, False, False],
            "C": [True, False, True, False],
        }
    )
    rules = mine_apriori_rules(tx, min_support=0.25, min_confidence=0.5)
    assert isinstance(rules, list)
    for rule in rules:
        assert {"antecedents", "consequents", "support", "confidence", "lift"} <= set(rule)


def test_label_propagation_runs():
    from app.ml.semi_supervised.label_propagation import run_label_propagation

    rng = np.random.RandomState(0)
    X = rng.rand(30, 4)
    y = np.full(30, -1)
    y[:10] = 0
    y[10:15] = 1
    out = run_label_propagation(X, y)
    assert out["predictions"].shape == (30,)
    assert set(np.unique(out["predictions"])) <= {0.0, 1.0}
