"""Step 11 — audit dedup/metrics, regenerate directional final rules, curated shortlist."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent.parent
ART = ROOT / "artifacts/association/final"
CUR = ROOT / "artifacts/final/curated_rules"
CUR.mkdir(parents=True, exist_ok=True)
CHIPS = ["isac_v1", "isac_v2", "alex"]
N_TX = {"isac_v1": 2350, "isac_v2": 746, "alex": 1139}
DATA = ROOT / "data/raw/allergenchipchallenge-data-corrected-final-hdh-sfa.csv"
TEXT_COLS = ["Treatment_of_rhinitis", "Treatment_of_athsma", "Age_of_onsets",
             "General_cofactors", "Treatment_of_atopic_dematitis"]

# ---------- 1. regenerate final_rules WITHOUT inverse dedup (audit fix) ------------
# Source: rules_ms0p05_conf0p7.parquet already contains BOTH directions.
regen_report = {}
for chip in CHIPS:
    src = ART / chip / "rules_ms0p05_conf0p7.parquet"
    R = pd.read_parquet(src)
    R = R[R["support_count"] >= 10].copy()
    R = R.sort_values(["lift", "support"], ascending=[False, False])
    R.to_parquet(ART / chip / "final_rules.parquet", index=False)
    # count inverse pairs present now
    keys = set(R["antecedents"] + " -> " + R["consequents"])
    inv_present = int((R["consequents"] + " -> " + R["antecedents"]).isin(keys).sum())
    regen_report[chip] = {"rows": len(R), "inverse_pairs_present": inv_present}
    print(f"{chip}: regenerated final_rules = {len(R)} rows, "
          f"inverse-direction rows present = {inv_present}")

# ---------- 2. metric audit on random sample --------------------------------------
df = pd.read_csv(DATA, sep=";", decimal=",", encoding="utf-8-sig",
                 low_memory=False, dtype={c: "string" for c in TEXT_COLS})
ALLERGEN_COLS = list(df.columns[15:])
X = df[ALLERGEN_COLS].apply(pd.to_numeric, errors="coerce")

CHIPMAP = {"isac_v1": "ISAC_V1", "isac_v2": "ISAC_V2", "alex": "ALEX"}
audit_rows = []
rng = np.random.RandomState(11)
for chip in CHIPS:
    idx = df.index[df["Chip_Type"] == CHIPMAP[chip]]
    Xc = X.loc[idx]
    panel = [c for c in ALLERGEN_COLS if Xc[c].notna().any()]
    V = Xc[panel]
    known = V.notna() & (V != -1)
    B = pd.DataFrame(pd.NA, index=V.index, columns=panel, dtype="boolean")
    B = B.mask(known & (V > 0.3), True).mask(known & ~(V > 0.3), False)
    keep = B.notna().all(axis=1)
    Bbool = B.loc[keep].astype(bool)  # complete-case boolean matrix
    n = len(Bbool)
    R = pd.read_parquet(ART / chip / "final_rules.parquet")
    sample = pd.concat([R.head(60), R.sample(140, random_state=11)])
    item_cache = {}
    def col(c):
        if c not in item_cache:
            item_cache[c] = Bbool[c].values
        return item_cache[c]
    for _, r in sample.iterrows():
        a_items = r["antecedents"].split(",")
        c_items = r["consequents"].split(",")
        union = a_items + c_items
        mask_ac = np.ones(n, dtype=bool)
        mask_a = np.ones(n, dtype=bool)
        mask_c = np.ones(n, dtype=bool)
        for c in union: mask_ac &= col(c)
        for c in a_items: mask_a &= col(c)
        for c in c_items: mask_c &= col(c)
        sup_ac = mask_ac.mean(); sup_a = mask_a.mean(); sup_c = mask_c.mean()
        conf = sup_ac / sup_a if sup_a else np.nan
        lift = sup_ac / (sup_a * sup_c) if sup_a * sup_c else np.nan
        lev = sup_ac - sup_a * sup_c
        conv = (1 - sup_c) / (1 - conf) if conf < 1 else np.inf
        cnt = int(mask_ac.sum())
        audit_rows.append({
            "chip": chip,
            "d_support": abs(sup_ac - r["support"]),
            "d_confidence": abs(conf - r["confidence"]),
            "d_lift": abs(lift - r["lift"]),
            "d_leverage": abs(lev - r["leverage"]),
            "d_conviction": (abs(conv - r["conviction"]) if np.isfinite(conv) and np.isfinite(r["conviction"]) else (0.0 if conv == r["conviction"] else np.nan)),
            "d_count": abs(cnt - r["support_count"]),
            "count_is_int": float(r["support_count"]).is_integer(),
            "count_eq_round": cnt == int(round(r["support"] * n)),
        })
    print(f"{chip}: audited {len(sample)} rules against transaction matrix (n={n})")

A = pd.DataFrame(audit_rows)
print("\nMax abs diffs across", len(A), "audited rules:")
print(A[["d_support","d_confidence","d_lift","d_leverage","d_conviction","d_count"]].max())
print("support_count all integers:", bool(A["count_is_int"].all()))
print("support_count == round(support*n_tx) all:", bool(A["count_eq_round"].all()))
A.to_csv(ART / "metric_audit.csv", index=False)
