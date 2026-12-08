"""Read-only access to the approved association-mining artifacts.

All data served by the API originates from the finalized Step 10/11
artifacts under ``artifacts/``. No models are retrained and no patient-level
records (including Patient_ID) are exposed — only aggregated rule statistics.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd

from app.schemas.association import (
    AlgorithmComparisonRow,
    ChipDatasetStats,
    ChipResultSummary,
    MinedRule,
)

DISCLAIMER = (
    "These results identify statistical co-occurrence patterns in "
    "allergen-specific IgE measurements. They do not establish causation, "
    "diagnose allergies, or replace professional medical evaluation."
)

CHIPS = ("isac_v1", "isac_v2", "alex")

_root = Path(__file__).resolve().parents[3]
ARTIFACTS = _root / "artifacts"

_curated_cache: dict[str, list[dict[str, Any]]] = {}
_full_cache: dict[str, pd.DataFrame] = {}


def _read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _curated_path(chip: str) -> Path:
    return ARTIFACTS / "final" / "curated_rules" / f"{chip}_curated_rules.csv"


def _final_rules_path(chip: str) -> Path:
    return ARTIFACTS / "association" / "final" / chip / "final_rules.parquet"


def get_chip_stats() -> dict[str, ChipDatasetStats] | None:
    """Per-chip verified dataset statistics, or None when unavailable."""
    path = ARTIFACTS / "final" / "dataset_stats.json"
    if not path.is_file():
        return None
    raw = _read_json(path)
    return {chip: ChipDatasetStats(**stats) for chip, stats in raw.items()}


def get_summary() -> dict[str, ChipResultSummary] | None:
    """Selected configuration and rule counts per chip."""
    summary_path = ARTIFACTS / "final" / "curated_rules" / "curation_summary.json"
    config_path = ARTIFACTS / "association" / "final" / "config_summary.csv"
    if not (summary_path.is_file() and config_path.is_file()):
        return None
    curation = _read_json(summary_path)
    config = pd.read_csv(config_path)
    selected = config[(config["min_support"] == 0.05) & (config["min_confidence"] == 0.7)]
    out: dict[str, ChipResultSummary] = {}
    for _, row in selected.iterrows():
        chip = str(row["chip"]).lower()
        cur = curation.get(chip, {})
        out[chip] = ChipResultSummary(
            chip=chip,
            min_support=float(row["min_support"]),
            min_confidence=float(row["min_confidence"]),
            max_len=4,
            n_final_rules=int(row["n_rules"]),
            n_curated_rules=int(cur.get("n", 0)),
            mean_lift=float(row["mean_lift"]) if pd.notna(row["mean_lift"]) else None,
            median_lift=float(row["median_lift"]) if pd.notna(row["median_lift"]) else None,
            min_support_count=int(row["min_support_count"]) if pd.notna(row["min_support_count"]) else None,
        )
    return out or None


def _load_curated(chip: str) -> list[dict[str, Any]]:
    if chip not in _curated_cache:
        df = pd.read_csv(_curated_path(chip))
        records = df.to_dict("records")
        for r in records:
            r["chip"] = chip
            r["scope"] = "curated"
            r["antecedents"] = [a.strip() for a in str(r["antecedents"]).split(",")]
            r["consequents"] = [c.strip() for c in str(r["consequents"]).split(",")]
            for col in ("support", "confidence", "lift", "leverage", "conviction"):
                r[col] = float(r[col]) if pd.notna(r[col]) else None
            r["support_count"] = int(r["support_count"])
            r["rule_id"] = f"{','.join(r['antecedents'])} -> {','.join(r['consequents'])}"
        _curated_cache[chip] = records
    return _curated_cache[chip]


def _load_full(chip: str) -> pd.DataFrame:
    if chip not in _full_cache:
        path = _final_rules_path(chip)
        if not path.is_file():
            raise FileNotFoundError(f"Final rules not found for {chip}: {path}")
        df = pd.read_parquet(path)
        keep = [
            "antecedents", "consequents", "support", "confidence", "lift",
            "leverage", "conviction", "support_count", "rule_id",
            "jaccard", "zhangs_metric", "kulczynski",
        ]
        df = df[[c for c in keep if c in df.columns]].copy()
        _full_cache[chip] = df
    return _full_cache[chip]


def _matches_allergen(record_ante: list[str], record_cons: list[str], term: str) -> bool:
    t = term.strip().lower()
    if not t:
        return True
    return any(t in a.lower() for a in record_ante + record_cons)


def list_rules(
    chip: str | None = None,
    scope: str = "curated",
    min_confidence: float = 0.0,
    min_support: float = 0.0,
    min_lift: float = 0.0,
    allergen: str | None = None,
    limit: int = 100,
    offset: int = 0,
    sort: str = "support_count",
) -> tuple[list[MinedRule], int]:
    """Return filtered rules and the total match count (before pagination)."""
    chips = [chip] if chip else list(CHIPS)
    rules: list[MinedRule] = []

    if scope == "curated":
        for c in chips:
            path = _curated_path(c)
            if not path.is_file():
                continue
            for r in _load_curated(c):
                if r["confidence"] < min_confidence:
                    continue
                if r["support"] < min_support:
                    continue
                if r["lift"] < min_lift:
                    continue
                if allergen and not _matches_allergen(r["antecedents"], r["consequents"], allergen):
                    continue
                rules.append(MinedRule(**{k: v for k, v in r.items() if k in MinedRule.model_fields}))
    elif scope == "full":
        for c in chips:
            path = _final_rules_path(c)
            if not path.is_file():
                continue
            df = _load_full(c)
            mask = (
                (df["confidence"] >= min_confidence)
                & (df["support"] >= min_support)
                & (df["lift"] >= min_lift)
            )
            if allergen:
                t = allergen.strip().lower()
                mask &= df["antecedents"].str.lower().str.contains(t, regex=False) | df[
                    "consequents"
                ].str.lower().str.contains(t, regex=False)
            sub = df.loc[mask]
            sort_col = sort if sort in sub.columns else "support_count"
            ascending = sort_col in {"antecedents", "consequents", "rule_id"}
            sub = sub.sort_values(sort_col, ascending=ascending)
            for _, row in sub.iterrows():
                rules.append(
                    MinedRule(
                        rule_id=str(row["rule_id"]),
                        chip=c,
                        antecedents=[a.strip() for a in str(row["antecedents"]).split(",")],
                        consequents=[x.strip() for x in str(row["consequents"]).split(",")],
                        support=float(row["support"]),
                        confidence=float(row["confidence"]),
                        lift=float(row["lift"]),
                        leverage=float(row["leverage"]) if pd.notna(row.get("leverage")) else None,
                        conviction=(
                            float(row["conviction"])
                            if pd.notna(row.get("conviction")) and row.get("conviction") != float("inf")
                            else None
                        ),
                        support_count=int(row["support_count"]),
                        scope="full",
                    )
                )
    else:
        raise ValueError(f"Unknown scope: {scope}")

    total = len(rules)
    return rules[offset : offset + limit], total


def get_rule_detail(chip: str, rule_id: str, scope: str = "curated") -> MinedRule | None:
    """Look up a single rule by its rule_id within a chip."""
    if scope == "curated":
        for r in _load_curated(chip):
            if r["rule_id"] == rule_id:
                return MinedRule(**{k: v for k, v in r.items() if k in MinedRule.model_fields})
        return None
    df = _load_full(chip)
    match = df.loc[df["rule_id"] == rule_id]
    if match.empty:
        return None
    row = match.iloc[0]
    return MinedRule(
        rule_id=str(row["rule_id"]),
        chip=chip,
        antecedents=[a.strip() for a in str(row["antecedents"]).split(",")],
        consequents=[x.strip() for x in str(row["consequents"]).split(",")],
        support=float(row["support"]),
        confidence=float(row["confidence"]),
        lift=float(row["lift"]),
        leverage=float(row["leverage"]) if pd.notna(row.get("leverage")) else None,
        conviction=(
            float(row["conviction"])
            if pd.notna(row.get("conviction")) and row.get("conviction") != float("inf")
            else None
        ),
        support_count=int(row["support_count"]),
        scope="full",
    )


def list_allergens(chip: str | None = None) -> list[dict[str, str]]:
    """Distinct allergen codes appearing in curated rules, per chip."""
    chips = [chip] if chip else list(CHIPS)
    found: dict[str, set[str]] = {}
    for c in chips:
        path = _curated_path(c)
        if not path.is_file():
            continue
        codes: set[str] = set()
        for r in _load_curated(c):
            codes.update(r["antecedents"])
            codes.update(r["consequents"])
        found[c] = codes
    return [
        {"chip": c, "code": code}
        for c in chips
        for code in sorted(found.get(c, set()))
    ]


def get_comparison() -> dict[str, Any] | None:
    """Apriori vs FP-Growth itemset/rule counts and runtimes."""
    itemset_path = ARTIFACTS / "association" / "comparisons" / "itemset_comparison.csv"
    rule_path = ARTIFACTS / "association" / "comparisons" / "rule_comparison.csv"
    if not (itemset_path.is_file() and rule_path.is_file()):
        return None
    itemsets = pd.read_csv(itemset_path)
    rules = pd.read_csv(rule_path)
    itemset_rows = [
        AlgorithmComparisonRow(
            chip=str(r["chip"]).lower(),
            algorithm=str(r["algorithm"]),
            min_support=float(r["min_support"]),
            max_len=int(r["max_len"]),
            n_itemsets=int(r["n_itemsets"]),
            n_transactions=None,
            time_s=float(r["time_s"]),
        ).model_dump()
        for _, r in itemsets.iterrows()
    ]
    rule_rows = [
        {
            "chip": str(r["chip"]).lower(),
            "min_support": float(r["min_support"]),
            "min_confidence": float(r["min_confidence"]),
            "n_rules": int(r["n_rules"]),
            "mean_lift": float(r["mean_lift"]),
            "max_lift": float(r["max_lift"]),
        }
        for _, r in rules.iterrows()
    ]
    return {"itemsets": itemset_rows, "rules": rule_rows}


def get_experiment_metadata() -> list[dict[str, Any]] | None:
    """Step-10 final-training metadata rows (both algorithms + rule counts)."""
    path = ARTIFACTS / "association" / "final" / "experiment_metadata.csv"
    if not path.is_file():
        return None
    df = pd.read_csv(path)
    return df.where(pd.notna(df), None).to_dict("records")
