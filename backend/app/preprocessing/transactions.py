"""Transaction construction for association mining."""

from __future__ import annotations

import pandas as pd


def build_transactions(
    df: pd.DataFrame,
    item_column: str,
    transaction_column: str,
) -> pd.DataFrame:
    """Build a one-hot encoded transaction dataframe.

    Parameters
    ----------
    df:
        Source dataframe containing one row per (transaction, item) pair or
        per transaction with item lists.
    item_column:
        Column holding item identifiers (e.g. allergen names).
    transaction_column:
        Column identifying the transaction (e.g. patient/sample pseudo-id).

    Returns
    -------
    pd.DataFrame
        One-hot encoded boolean dataframe suitable for mlxtend.
    """
    long = df[[transaction_column, item_column]].dropna()
    wide = pd.crosstab(long[transaction_column], long[item_column]).astype(bool)
    return wide


def item_frequencies(transactions: pd.DataFrame) -> pd.DataFrame:
    """Return per-item support (fraction of transactions containing item)."""
    return transactions.mean().sort_values(ascending=False).rename("support").to_frame()
