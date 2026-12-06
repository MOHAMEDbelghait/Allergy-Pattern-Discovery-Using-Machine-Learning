"""FP-Growth association rule mining via mlxtend."""

from __future__ import annotations

from typing import Any

import pandas as pd
from mlxtend.frequent_patterns import association_rules, fpgrowth

from app.ml.association.apriori import _rules_to_dicts


def mine_fpgrowth_rules(
    transactions: pd.DataFrame,
    min_support: float = 0.01,
    min_confidence: float = 0.5,
    min_lift: float = 1.0,
    max_len: int | None = None,
    low_memory: bool = True,
) -> list[dict[str, Any]]:
    """Mine association rules with the FP-Growth algorithm.

    Same contract as :func:`app.ml.association.apriori.mine_apriori_rules`.
    """
    frequent = fpgrowth(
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
    return _rules_to_dicts(rules, algorithm="fpgrowth")
