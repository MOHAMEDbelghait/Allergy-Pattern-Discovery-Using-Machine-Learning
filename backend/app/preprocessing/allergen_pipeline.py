"""End-to-end preprocessing of the Allergen Chip Challenge (ACC) dataset.

Turns the raw ACC CSV into analysis-ready tables for the three project tracks:

* association mining  -> per-chip and common-allergen transaction tables
* clustering          -> log-scaled, chip-standardized IgE matrix
* semi-supervised     -> encoded clinical features (``9`` kept as "unknown")

Conventions follow ``notebooks/02_data_cleaning.ipynb``:

* positivity rule ``value > 0.3`` (ACC authors' convention, Martinroche et al.)
* ``-1`` and missing measurements are **unknown** (NA), never 0 / negative
* allergens a chip does not measure are NA, never negative
* the raw allergen block is never modified in place

Run from ``backend/``::

    python -m app.preprocessing.allergen_pipeline            # default raw file
    python -m app.preprocessing.allergen_pipeline path/to.csv
"""

from __future__ import annotations

import json
import sys
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

RAW_FILENAME = "allergenchipchallenge-data-corrected-final-hdh-sfa.csv"
FIRST_ALLERGEN_COL = "Act_d_1"
CHIP_COL = "Chip_Type"
ID_COL = "Patient_ID"

POSITIVE_THRESHOLD = 0.3   # strict: value > 0.3
UNKNOWN_IGE = -1           # documented "unknown" allergen reading
UNKNOWN_CODE = "9"         # clinical "unknown / not relevant" code
MAX_AGE = 100
RARE_REGION_MIN = 20

SINGLE_CODE_COLS = ["Rural_or_urban_area", "Skin_Symptoms"]
# Comma-capable code fields: "1,3" is a list of codes, NOT the decimal 1.3.
MULTI_CODE_COLS = [
    "Treatment_of_rhinitis",
    "Treatment_of_athsma",
    "Age_of_onsets",
    "General_cofactors",
    "Treatment_of_atopic_dematitis",
]

# Isoforms / references of the same molecule measured under different names on
# different chips. Unmerged, they produce trivial "A -> A'" rules with huge lift.
DUPLICATE_MOLECULES = {
    "Cor_a_1": ["Cor_a_1.0101", "Cor_a_1.0103", "Cor_a_1.0401"],
    "Hev_b_6": ["Hev_b_6", "Hev_b_6.01", "Hev_b_6.02"],
    "Ole_e_7": ["Ole_e_7", "Ole_e_7_RUO"],
}


@dataclass
class PipelineResult:
    clinical: pd.DataFrame            # encoded clinical/demographic features, index = Patient_ID
    ige: pd.DataFrame                 # cleaned IgE values (NaN = not measured / unknown)
    positive: pd.DataFrame            # nullable boolean: True / False / <NA>
    common_allergens: list[str]
    panels: dict[str, list[str]]      # allergens measured on each chip
    x_cluster: pd.DataFrame           # clustering matrix (sensitized patients only)
    transactions: dict[str, pd.DataFrame] = field(default_factory=dict)
    stats: dict = field(default_factory=dict)


# --------------------------------------------------------------------------- loading
def load_raw(path: str | Path) -> pd.DataFrame:
    """Load the raw CSV as text so code lists like ``"1,3"`` survive intact."""
    df = pd.read_csv(path, sep=";", dtype=str, encoding="utf-8-sig")
    df.columns = df.columns.str.strip()
    if not df[ID_COL].is_unique:
        raise ValueError("Patient_ID is not unique")
    return df


def allergen_columns(df: pd.DataFrame) -> list[str]:
    cols = list(df.columns)
    return cols[cols.index(FIRST_ALLERGEN_COL):]


# --------------------------------------------------------------------------- allergens
def clean_allergens(
    df: pd.DataFrame, merge_duplicates: bool = True
) -> tuple[pd.DataFrame, dict]:
    """Parse IgE values; ``-1`` -> NaN (unknown); optionally merge isoform duplicates."""
    cols = allergen_columns(df)
    ige = df[cols].apply(
        lambda s: pd.to_numeric(s.str.replace(",", ".", regex=False), errors="coerce")
    )
    ige.index = df[ID_COL].values
    ige.index.name = ID_COL

    is_unknown = np.isclose(ige, UNKNOWN_IGE)
    stats = {
        "n_minus1_cells": int(is_unknown.sum()),
        "n_other_negative_cells": int(((ige < 0) & ~is_unknown).sum().sum()),
    }
    ige = ige.mask(is_unknown)
    ige = ige.mask(ige < 0)  # any other negative reading is also unusable

    if merge_duplicates:
        merged, drop = {}, []
        for name, members in DUPLICATE_MOLECULES.items():
            present = [c for c in members if c in ige.columns]
            if present:
                merged[name] = ige[present].max(axis=1, skipna=True)
                drop += present
        ige = pd.concat([ige.drop(columns=drop), pd.DataFrame(merged)], axis=1)
        stats["merged_molecules"] = {k: v for k, v in DUPLICATE_MOLECULES.items()}
    return ige, stats


def binarize(ige: pd.DataFrame, threshold: float = POSITIVE_THRESHOLD) -> pd.DataFrame:
    """True if value > threshold, False if recorded and not above, <NA> if unknown."""
    pos = (ige > threshold).astype("boolean")
    return pos.mask(ige.isna())


def chip_panels(ige: pd.DataFrame, chip: pd.Series) -> dict[str, list[str]]:
    """Allergens with at least one recorded value on each chip type."""
    return {
        c: [a for a in ige.columns if ige.loc[chip == c, a].notna().any()]
        for c in sorted(chip.unique())
    }


# --------------------------------------------------------------------------- clinical
def _parse_codes(value) -> set[str] | None:
    if pd.isna(value) or str(value).strip() == "":
        return None
    return {c.strip() for c in str(value).split(",") if c.strip()}


def encode_multi_code(series: pd.Series, name: str) -> pd.DataFrame:
    """One binary column per code; rows with unknown (``9``/empty) stay NaN."""
    parsed = series.map(_parse_codes)
    unknown = parsed.map(lambda s: s is None or s == {UNKNOWN_CODE})
    out = {f"{name}__unknown": unknown.astype(int)}
    codes = sorted({c for s in parsed.dropna() for c in s} - {UNKNOWN_CODE, "0"}, key=int)
    for code in codes:
        col = parsed.map(lambda s, c=code: int(s is not None and c in s))
        out[f"{name}__{code}"] = col.where(~unknown, np.nan)
    return pd.DataFrame(out, index=series.index)


def encode_clinical(df: pd.DataFrame) -> pd.DataFrame:
    parts: dict[str, pd.Series] = {CHIP_COL: df[CHIP_COL]}

    age = pd.to_numeric(df["Age"], errors="coerce")
    parts["Age_missing"] = age.isna().astype(int)
    parts["Age"] = age.clip(0, MAX_AGE).fillna(age.median())

    gender = pd.to_numeric(df["Gender"], errors="coerce")  # 1 = male, 0 = female
    parts["Gender_missing"] = gender.isna().astype(int)
    parts["Gender_male"] = gender

    month = pd.to_numeric(df["Blood_Month_sample"], errors="coerce")
    parts["Month_missing"] = month.isna().astype(int)
    parts["Month_sin"] = np.sin(2 * np.pi * month / 12).fillna(0)
    parts["Month_cos"] = np.cos(2 * np.pi * month / 12).fillna(0)

    region = df["French_Region"].fillna("regionOther")
    counts = region.value_counts()
    parts["Region"] = region.where(region.map(counts) >= RARE_REGION_MIN, "regionOther")
    # French_Residence_Department (82 levels) intentionally dropped; Region keeps geography.

    out = pd.DataFrame(parts)
    for col in SINGLE_CODE_COLS:
        v = df[col].str.strip().replace({UNKNOWN_CODE: "unknown"})
        out = out.join(pd.get_dummies(v, prefix=col, dtype=int))
    for col in MULTI_CODE_COLS:
        out = out.join(encode_multi_code(df[col], col))

    # Derived from IgE by construction -> reference only, never a model feature/label.
    out["Sensitization_original"] = pd.to_numeric(df["Sensitization"], errors="coerce")
    out.index = df[ID_COL].values
    out.index.name = ID_COL
    return out


# --------------------------------------------------------------------------- derived tables
def complete_case_transactions(positive: pd.DataFrame) -> pd.DataFrame:
    """Plain-bool transactions; patients with any unknown cell are dropped (no NA -> False)."""
    complete = positive.notna().all(axis=1)
    return positive.loc[complete].astype(bool)


def cluster_matrix(
    ige: pd.DataFrame, positive: pd.DataFrame, chip: pd.Series, allergens: list[str]
) -> pd.DataFrame:
    """log1p IgE on ``allergens``, z-scored within each chip (ISAC ISU vs ALEX kUA/L).

    Keeps complete, sensitized patients only (>= 1 positive among ``allergens``);
    non-sensitized patients would otherwise form one trivial cluster.
    """
    x = ige[allergens]
    keep = x.notna().all(axis=1) & positive[allergens].fillna(False).any(axis=1)
    x = np.log1p(x.loc[keep])
    chip = chip.loc[keep]
    out = x.copy()
    for c in chip.unique():
        rows = chip == c
        block = x.loc[rows]
        out.loc[rows] = (block - block.mean()) / block.std(ddof=0).replace(0, 1)
    return out


# --------------------------------------------------------------------------- pipeline
def run_pipeline(df: pd.DataFrame, merge_duplicates: bool = True) -> PipelineResult:
    ige, stats = clean_allergens(df, merge_duplicates=merge_duplicates)
    clinical = encode_clinical(df)
    chip = clinical[CHIP_COL]
    positive = binarize(ige)
    panels = chip_panels(ige, chip)
    common = [a for a in ige.columns if all(a in p for p in panels.values())]

    transactions = {}
    for c, panel in panels.items():
        transactions[c] = complete_case_transactions(positive.loc[chip == c, panel])
    transactions["common"] = complete_case_transactions(positive[common])

    x_cluster = cluster_matrix(ige, positive, chip, common)

    clinical = clinical.assign(
        n_positive_measured=positive.fillna(False).sum(axis=1).astype(int),
        n_positive_common=positive[common].fillna(False).sum(axis=1).astype(int),
        in_x_cluster=clinical.index.isin(x_cluster.index).astype(int),
    )

    stats.update({
        "patients": int(len(df)),
        "allergens": int(ige.shape[1]),
        "chips": chip.value_counts().to_dict(),
        "panel_sizes": {c: len(p) for c, p in panels.items()},
        "common_allergens": len(common),
        "transactions": {k: list(v.shape) for k, v in transactions.items()},
        "x_cluster_shape": list(x_cluster.shape),
        "positive_rule": f"value > {POSITIVE_THRESHOLD}",
    })
    return PipelineResult(clinical, ige, positive, common, panels, x_cluster, transactions, stats)


def write_outputs(result: PipelineResult, processed_dir: Path, transactions_dir: Path) -> None:
    processed_dir.mkdir(parents=True, exist_ok=True)
    transactions_dir.mkdir(parents=True, exist_ok=True)
    result.clinical.to_csv(processed_dir / "clinical_features.csv")
    result.ige.to_csv(processed_dir / "ige_clean.csv")
    result.positive.astype("Int8").to_csv(processed_dir / "positive_matrix.csv")
    result.x_cluster.to_csv(processed_dir / "x_cluster.csv")
    for name, tx in result.transactions.items():
        tx.to_csv(transactions_dir / f"transactions_{name.lower()}.csv")
    (processed_dir / "preprocessing_report.json").write_text(
        json.dumps(result.stats, indent=2, default=str), encoding="utf-8"
    )


def main(argv: list[str] | None = None) -> PipelineResult:
    from app.core.config import get_settings

    settings = get_settings()
    argv = sys.argv[1:] if argv is None else argv
    path = Path(argv[0]) if argv else settings.data_raw_dir / RAW_FILENAME
    result = run_pipeline(load_raw(path))
    write_outputs(result, settings.data_processed_dir, settings.data_transactions_dir)
    print(json.dumps(result.stats, indent=2, default=str))
    return result


if __name__ == "__main__":
    main()
