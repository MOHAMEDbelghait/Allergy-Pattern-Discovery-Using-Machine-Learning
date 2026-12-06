"""Apriori association rule mining via mlxtend."""

from __future__ import annotations

from typing import Any

import pandas as pd
from mlxtend.frequent_patterns import association_rules, apriori


def mine_apriori_rules(
    transactions: pd.DataFrame,
    min_support: float = 0.01,
    min_confidence: float = 0.5,
    min_lift: float = 1.0,
    max_len: int | None = None,
    low_memory: bool = True,
) -> list[dict[str, Any]]:
    """Mine association rules with the Apriori algorithm.

    Parameters
    ----------
    transactions:
        One-hot encoded transaction dataframe (boolean item columns).
    min_support, min_confidence, min_lift:
        Standard mlxtend thresholds.
    max_len:
        Optional maximum itemset size.

    Returns
    -------
    list[dict]
        Rule dicts with antecedents/consequents as sorted item lists plus
        support, confidence and lift.
    """
    frequent = apriori(
        transactions,
        min_support=min_support,
        use_colnames=True,
        max_len=max_len,
        low_memory=low_memory,
    )
    if frequent.empty:
        return []
    rules = association_rules(
        frequent,
        metric="confidence",
        min_threshold=min_confidence,
    )
    rules = rules[rules["lift"] >= min_lift]
    return _rules_to_dicts(rules, algorithm="apriori")


def _rules_to_dicts(rules: pd.DataFrame, algorithm: str) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for _, row in rules.iterrows():
        out.append(
            {
                "antecedents": sorted(row["antecedents"]),
                "consequents": sorted(row["consequents"]),
                "support": float(row["support"]),
                "confidence": float(row["confidence"]),
                "lift": float(row["lift"]),
                "algorithm": algorithm,
            }
        )
    return out
