"""Step 10 — final association experiment configs, evaluation, selection, artifacts.

Reuses the approved Step-7 transaction construction verbatim (same threshold >0.3,
same complete-case handling). Runs ONLY the final configs: ms {0.02, 0.05},
max_len=4, rules conf {0.5, 0.7}. No classifiers, no clustering.
"""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from mlxtend.frequent_patterns import apriori, fpgrowth, association_rules

ROOT = Path(__file__).parent.parent
DATA = ROOT / "data/raw/allergenchipchallenge-data-corrected-final-hdh-sfa.csv"
ART = ROOT / "artifacts/association"
FINAL = ART / "final"
FINAL.mkdir(parents=True, exist_ok=True)

TEXT_COLS = ["Treatment_of_rhinitis", "Treatment_of_athsma", "Age_of_onsets",
             "General_cofactors", "Treatment_of_atopic_dematitis"]
CHIPS = ["ISAC_V1", "ISAC_V2", "ALEX"]
MIN_SUPP = [0.02, 0.05]
MIN_CONFS = [0.5, 0.7]
MAX_LEN = 4
MIN_COUNT_FLAG = 10  # flag rules supported by <10 patients

# ---------- approved preprocessing (identical to 03_association_mining.ipynb) ----
df = pd.read_csv(DATA, sep=";", decimal=",", encoding="utf-8-sig",
                 low_memory=False, dtype={c: "string" for c in TEXT_COLS})
ALLERGEN_COLS = list(df.columns[15:])
X = df[ALLERGEN_COLS].apply(pd.to_numeric, errors="coerce")

panel_cols, binary = {}, {}
for chip in CHIPS:
    idx = df.index[df["Chip_Type"] == chip]
    Xc = X.loc[idx]
    panel = [c for c in ALLERGEN_COLS if Xc[c].notna().any()]
    panel_cols[chip] = panel
    V = Xc[panel]
    known = V.notna() & (V != -1)                      # -1 stays unknown, never negative
    B = pd.DataFrame(pd.NA, index=V.index, columns=panel, dtype="boolean")
    B = B.mask(known & (V > 0.3), True).mask(known & ~(V > 0.3), False)
    out = pd.DataFrame(index=V.index)
    out["Patient_ID"] = df.loc[idx, "Patient_ID"].values
    out["Chip_Type"] = chip
    for c in panel:
        out[c] = B[c]
    binary[chip] = out

# validation vs Step-5 approved numbers
assert int((binary["ISAC_V1"].drop(columns=["Patient_ID", "Chip_Type"]) == True).sum().sum()) == 32296
assert int((binary["ISAC_V2"].drop(columns=["Patient_ID", "Chip_Type"]) == True).sum().sum()) == 8814
assert int((binary["ALEX"].drop(columns=["Patient_ID", "Chip_Type"]) == True).sum().sum()) == 21290
assert binary["ISAC_V1"].shape[0] == 2351 and binary["ISAC_V2"].shape[0] == 781 and binary["ALEX"].shape[0] == 1139

def is_pos(v):
    return v is not pd.NA and v is not None and bool(v)

def build_transactions(M, feat_cols):
    """Complete-case only (approved headline): drop patients with any unknown."""
    F = M[feat_cols]
    keep = F.notna().all(axis=1)
    F = F.loc[keep]
    T = F.apply(lambda row: frozenset(c for c, v in row.items() if is_pos(v)), axis=1)
    onehot = pd.DataFrame({c: (F[c] == True).astype(bool) for c in feat_cols}, index=F.index)
    onehot.index = M.loc[keep, "Patient_ID"].values
    return onehot, T

TX = {chip: build_transactions(binary[chip], panel_cols[chip])[0] for chip in CHIPS}
for chip in CHIPS:
    assert TX[chip].index.is_unique
    # chip isolation check: IDs are chip-specific
    assert set(TX[chip].index) == set(binary[chip].loc[binary[chip].drop(
        columns=["Patient_ID","Chip_Type"]).notna().all(axis=1), "Patient_ID"])

# ---------- run final configs -----------------------------------------------------
results = {}   # (chip, ms, algo) -> itemsets df + time
meta_rows = []

for chip in CHIPS:
    n_tx = TX[chip].shape[0]
    for ms in MIN_SUPP:
        fis = {}
        for algo in ["apriori", "fpgrowth"]:
            t0 = time.time()
            if algo == "apriori":
                fi = apriori(TX[chip], min_support=ms, use_colnames=True,
                             low_memory=True, max_len=MAX_LEN)
            else:
                fi = fpgrowth(TX[chip], min_support=ms, use_colnames=True, max_len=MAX_LEN)
            dt = time.time() - t0
            fis[algo] = (fi, dt)
            meta_rows.append({"chip": chip, "algorithm": algo, "min_support": ms,
                              "max_len": MAX_LEN, "n_transactions": n_tx,
                              "n_itemsets": len(fi), "time_s": round(dt, 2)})
        # equivalence check: identical itemset sets + supports
        a, f = fis["apriori"][0], fis["fpgrowth"][0]
        m = a.merge(f, on="itemsets", suffixes=("_a", "_f"))
        assert set(a["itemsets"]) == set(f["itemsets"]) and len(m) == len(a)
        assert float((m["support_a"] - m["support_f"]).abs().max()) < 1e-9
        (FINAL / chip.lower()).mkdir(exist_ok=True)
        fi_out = fis["fpgrowth"][0].copy()
        fi_out["itemsets"] = fi_out["itemsets"].apply(lambda s: ",".join(sorted(s)))
        fi_out.to_parquet(FINAL / chip.lower() / f"itemsets_ms{ms}.parquet",
                          index=False)
        t0 = time.time()
        rules = association_rules(fis["fpgrowth"][0], metric="confidence",
                                   min_threshold=0.5)
        gen_dt = time.time() - t0
        rules["antecedents"] = rules["antecedents"].apply(lambda s: ",".join(sorted(s)))
        rules["consequents"] = rules["consequents"].apply(lambda s: ",".join(sorted(s)))
        rules["support_count"] = (rules["support"] * n_tx).round().astype(int)
        rules["rule_id"] = rules["antecedents"] + " -> " + rules["consequents"]
        # derived metrics: leverage = sup(AC) - sup(A)*sup(C);
        # conviction = (1 - sup(C)) / (1 - confidence)
        fi_sup = dict(zip(fis["fpgrowth"][0]["itemsets"], fis["fpgrowth"][0]["support"]))
        rules["_fa"] = rules["antecedents"].apply(lambda s: frozenset(s.split(",")) if s else frozenset())
        rules["_fc"] = rules["consequents"].apply(lambda s: frozenset(s.split(",")) if s else frozenset())
        rules["leverage"] = rules.apply(
            lambda r: r["support"] - fi_sup[r["_fa"]] * fi_sup[r["_fc"]], axis=1)
        sup_c = rules["_fc"].map(fi_sup)
        rules["conviction"] = (1 - sup_c) / (1 - rules["confidence"])
        rules = rules.drop(columns=["_fa", "_fc"])
        for conf in MIN_CONFS:
            sub = rules[rules["confidence"] >= conf].copy()
            safe = f"ms{ms}_conf{conf}".replace(".", "p")
            sub.to_parquet(FINAL / chip.lower() / f"rules_{safe}.parquet", index=False)
        rules.to_parquet(FINAL / chip.lower() / f"rules_ms{ms}_conf0p5_full.parquet",
                         index=False)
        meta_rows.append({"chip": chip, "algorithm": "rules", "min_support": ms,
                          "min_confidence": 0.5, "n_rules": len(rules),
                          "n_rules_conf0p7": int((rules["confidence"] >= 0.7).sum()),
                          "gen_time_s": round(gen_dt, 2)})
        print(f"{chip} ms={ms}: itemsets a={len(fis['apriori'][0])}/f={len(fis['fpgrowth'][0])} "
              f"identical | rules@0.5={len(rules)} @0.7={int((rules['confidence']>=0.7).sum())} "
              f"gen={gen_dt:.0f}s", flush=True)
        del rules

pd.DataFrame(meta_rows).to_csv(FINAL / "experiment_metadata.csv", index=False)
print("metadata saved")
