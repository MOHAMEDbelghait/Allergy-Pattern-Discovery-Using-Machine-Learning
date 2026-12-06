"""Build notebooks/03_association_mining.ipynb — Step 7 experiments."""
import json
from pathlib import Path

NB_PATH = Path(__file__).parent / "03_association_mining.ipynb"
ART = "../artifacts/association"

cells = []


def md(src):
    cells.append({"cell_type": "markdown", "metadata": {},
                  "source": src.strip().splitlines(keepends=True)})


def code(src):
    cells.append({"cell_type": "code", "execution_count": None, "metadata": {},
                  "outputs": [], "source": src.strip().splitlines(keepends=True)})


md('''# 03 — Association Rule Mining: Apriori vs FP-Growth

## Step 7 — Frequent itemsets and association rules on binary allergen profiles

**Inputs:** the validated binary matrices from Step 5 (`> 0.3` primary threshold),
reproduced here with identical logic and re-validated against the documented
dimensions. Scenario A (all patients) is primary; B/C prepared per Step 6.

**Contract:** transactions = patients; items = allergens with binary value `1`.
`0`, `pd.NA` and `-1` are never items. No Patient_ID/Chip_Type/clinical variables
enter transactions. Association rules describe **co-occurrence only** — not
causation, allergy, or diagnosis.''')

code('''import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import time
import json
from pathlib import Path

DATA_PATH = Path("../data/raw/allergenchipchallenge-data-corrected-final-hdh-sfa.csv")
ART_DIR = Path("../artifacts/association")
ART_DIR.mkdir(parents=True, exist_ok=True)
for sub in ["isac_v1", "isac_v2", "alex", "common_allergens", "comparisons"]:
    (ART_DIR / sub).mkdir(parents=True, exist_ok=True)

TEXT_COLS = ["Treatment_of_rhinitis", "Treatment_of_athsma", "Age_of_onsets",
             "General_cofactors", "Treatment_of_atopic_dematitis"]

df_raw = pd.read_csv(DATA_PATH, sep=";", decimal=",", encoding="utf-8-sig",
                     low_memory=False, dtype={c: "string" for c in TEXT_COLS})
df_clean = df_raw.copy()
ALLERGEN_COLS = list(df_raw.columns[15:])

# --- reproduce Step 5 binary matrices (> 0.3) -----------------------------------
X = df_clean[ALLERGEN_COLS].apply(pd.to_numeric, errors="coerce")
CHIPS = ["ISAC_V1", "ISAC_V2", "ALEX"]
panel_cols = {}
binary = {}
for chip in CHIPS:
    idx = df_clean.index[df_clean["Chip_Type"] == chip]
    Xc = X.loc[idx]
    panel = [c for c in ALLERGEN_COLS if Xc[c].notna().any()]
    panel_cols[chip] = panel
    V = Xc[panel]
    known = V.notna() & (V != -1)
    B = pd.DataFrame(pd.NA, index=V.index, columns=panel, dtype="boolean")
    B = B.mask(known & (V > 0.3), True).mask(known & ~(V > 0.3), False)
    out = pd.DataFrame(index=V.index)
    out["Patient_ID"] = df_clean.loc[idx, "Patient_ID"].values
    out["Chip_Type"] = chip
    for c in panel:
        out[c] = B[c]
    binary[chip] = out

# validation against Step-5 documented dimensions
assert binary["ISAC_V1"].shape[0] == 2351 and len(panel_cols["ISAC_V1"]) == 112
assert binary["ISAC_V2"].shape[0] == 781 and len(panel_cols["ISAC_V2"]) == 112
assert binary["ALEX"].shape[0] == 1139 and len(panel_cols["ALEX"]) == 223
assert int((binary["ISAC_V1"].drop(columns=["Patient_ID","Chip_Type"]) == True).sum().sum()) == 32296
assert int((binary["ISAC_V2"].drop(columns=["Patient_ID","Chip_Type"]) == True).sum().sum()) == 8814
assert int((binary["ALEX"].drop(columns=["Patient_ID","Chip_Type"]) == True).sum().sum()) == 21290
print("Binary matrices reproduced and validated against Step 5:")
for chip in CHIPS:
    F = binary[chip].drop(columns=["Patient_ID", "Chip_Type"])
    print(f"  {chip}: {F.shape[0]} x {F.shape[1]} | positives={int((F==True).sum().sum())} | NA={int(F.isna().sum().sum())}")
''')

code('''# --- scenario group (Step 6): 37 identical ISAC_V2 profiles ----------------------
NON_ID_COLS = [c for c in df_clean.columns if c != "Patient_ID"]
dup_mask = df_clean.duplicated(subset=NON_ID_COLS, keep=False)
dups = df_clean.loc[dup_mask].copy()
key = dups[NON_ID_COLS].astype("string").fillna("<NA>").agg("\\x1f".join, axis=1)
dups["_grp"] = pd.factorize(key)[0]
sizes = dups.groupby("_grp").size()
big_grp = sizes.idxmax()
big_ids = set(dups.loc[dups["_grp"] == big_grp, "Patient_ID"])
assert len(big_ids) == 37 and dups.loc[dups["_grp"] == big_grp, "Chip_Type"].eq("ISAC_V2").all()
print(f"Largest identical-profile group: {len(big_ids)} ISAC_V2 patients (Scenario B/C target)")
''')

md('''## Transaction construction

- **Headline (complete-case):** one transaction per patient whose panel has **no**
  unknown cells (`NA`/`-1`). Excludes 1 ISAC_V1 + 35 ISAC_V2 patients; all 1,139 ALEX.
- **Sensitivity (recorded-only):** every patient kept; the transaction contains only
  items with binary value `1`. For the 36 `-1` patients, unknown cells are simply not
  items — this is **not** the same as "negative", and can slightly overstate their
  item absence. Documented caveat, not silently assumed.
- Empty transactions (all-zero profiles, e.g. the 37-member group) are kept: they
  contribute to the transaction count (support denominator) but contain no items.''')

code('''def one_hot_from_binary(M, feat_cols):
    """Return boolean one-hot frame (True=item present) for mlxtend."""
    F = M[feat_cols]
    return F.notna().all(axis=1), F.fillna(False).astype(bool) if False else F

def build_transactions(M, feat_cols, mode="complete"):
    """mode='complete': drop patients with any unknown. mode='recorded': keep all,
    items = value==True only (NA contributes nothing)."""
    F = M[feat_cols]
    ids = M["Patient_ID"]
    if mode == "complete":
        keep = F.notna().all(axis=1)
        F = F.loc[keep]
        ids = ids.loc[keep]
    else:
        F = F.copy()
    def is_pos(v):
        return v is not pd.NA and v is not None and bool(v)
    T = F.apply(lambda row: frozenset(c for c, v in row.items() if is_pos(v)), axis=1)
    onehot = pd.DataFrame(
        {c: (F[c] == True).fillna(False).astype(bool) for c in feat_cols},
        index=F.index)
    onehot.index = ids.values
    return onehot, T

def scenario_filter(onehot, scenario, chip):
    """Apply Step-6 scenario row filtering to a chip's transactions."""
    if scenario == "A" or chip != "ISAC_V2":
        return onehot
    if scenario == "B":
        keep = [i for i in onehot.index if i not in big_ids or i == sorted(big_ids)[0]]
    else:  # C
        keep = [i for i in onehot.index if i not in big_ids]
    return onehot.loc[keep]

# Build headline transaction sets (complete-case, Scenario A)
TX = {}
for chip in CHIPS:
    feat = panel_cols[chip]
    oh, T = build_transactions(binary[chip], feat, mode="complete")
    TX[chip] = oh
    lens = T.str.len()
    print(f"{chip} complete-case: {oh.shape[0]} transactions x {len(feat)} items | "
          f"items/tx mean={lens.mean():.2f} min={lens.min()} max={lens.max()} | "
          f"empty={int((lens==0).sum())}")
    assert oh.shape[1] == len(feat)
''')

md('''## Algorithms and documented adjustments

- `mlxtend.frequent_patterns.apriori` with **`low_memory=True`** (required — the default
  implementation did not finish in reasonable time on this data).
- `mlxtend.frequent_patterns.fpgrowth` (native implementation).
- `mlxtend.frequent_patterns.association_rules` for rule generation.

**Documented adjustment — `max_len=4`:** unbounded mining at `min_support=0.02` produced
**3.9M itemsets** on ISAC_V1 alone (57s for FP-Growth, and Apriori did not finish);
`min_support=0.01` was worse. We therefore cap itemset size at **4 items**
(antecedent+consequent ≤ 4), applied *identically* to both algorithms. This keeps all
pairwise and small-combination rules — the interpretable ones — while making the grid
computationally feasible. Both algorithms return identical itemsets under these
settings (verified per configuration), so rule sets are identical too; rules are
computed once per configuration and recorded for both algorithms.''')

code('''from mlxtend.frequent_patterns import apriori, fpgrowth, association_rules

MIN_SUPP = [0.01, 0.02, 0.05]
MIN_CONFS = [0.5, 0.7]
MAX_LEN = 4

def mine(algo, df, minsup):
    t0 = time.time()
    if algo == "apriori":
        fi = apriori(df, min_support=minsup, use_colnames=True,
                     low_memory=True, max_len=MAX_LEN)
    else:
        fi = fpgrowth(df, min_support=minsup, use_colnames=True, max_len=MAX_LEN)
    return fi, time.time() - t0

# ---- run itemset mining: 3 chips x 3 minsup x 2 algorithms ----------------------
itemset_results = {}   # (chip, minsup, algo) -> dict
for chip in CHIPS:
    df_tx = TX[chip]
    for ms in MIN_SUPP:
        for algo in ["apriori", "fpgrowth"]:
            fi, dt = mine(algo, df_tx, ms)
            itemset_results[(chip, ms, algo)] = {"df": fi, "time": dt}
            print(f"{chip} ms={ms} {algo}: {len(fi)} itemsets in {dt:.1f}s", flush=True)

# verify algorithm agreement per configuration
# (row ORDER differs between algorithms; compare itemset sets + merged supports)
print("\\nAlgorithm agreement check:")
for chip in CHIPS:
    for ms in MIN_SUPP:
        a = itemset_results[(chip, ms, "apriori")]["df"]
        f = itemset_results[(chip, ms, "fpgrowth")]["df"]
        sets_equal = set(a["itemsets"]) == set(f["itemsets"])
        merged = a.merge(f, on="itemsets", suffixes=("_a", "_f"))
        sup_equal = len(merged) == len(a) and \\
            float((merged["support_a"] - merged["support_f"]).abs().max()) < 1e-9
        same = sets_equal and sup_equal
        print(f"  {chip} ms={ms}: identical itemsets = {same} "
              f"(n={len(a)}/{len(f)}, max |dsupport|="
              f"{float((merged['support_a'] - merged['support_f']).abs().max()):.2e})")
        assert same, f"{chip} ms={ms}: algorithms disagree — investigate"
''')

code('''# ---- association rules: once per (chip, minsup); conf 0.7 = subset of 0.5 --------
rule_results = {}      # (chip, minsup, conf) -> rules df
rule_meta = {}
for chip in CHIPS:
    outdir = ART_DIR / chip.lower()
    for ms in MIN_SUPP:
        fi = itemset_results[(chip, ms, "fpgrowth")]["df"]  # identical to apriori
        t0 = time.time()
        rules = association_rules(fi, metric="confidence", min_threshold=0.5)
        rules["antecedents"] = rules["antecedents"].apply(lambda s: ",".join(sorted(s)))
        rules["consequents"] = rules["consequents"].apply(lambda s: ",".join(sorted(s)))
        rules["rule_id"] = rules["antecedents"] + " -> " + rules["consequents"]
        dt = time.time() - t0
        for conf in MIN_CONFS:
            sub = rules[rules["confidence"] >= conf].copy()
            rule_results[(chip, ms, conf)] = sub
            rule_meta[(chip, ms, conf)] = {"n_rules": len(sub), "gen_time_s": round(dt, 2)}
        # persist (parquet for size; rules can be millions of rows)
        fi_out = fi.copy()
        fi_out["itemsets"] = fi_out["itemsets"].apply(lambda s: ",".join(sorted(s)))
        safe = str(ms).replace(".", "p")
        fi_out.to_parquet(outdir / f"itemsets_minsup{safe}.parquet", index=False)
        rules.to_parquet(outdir / f"rules_minsup{safe}_conf0p5.parquet", index=False)
        rules[rules["confidence"] >= 0.7].to_parquet(
            outdir / f"rules_minsup{safe}_conf0p7.parquet", index=False)
        print(f"{chip} ms={ms}: {len(rules)} rules @conf>=0.5 "
              f"({len(rules[rules['confidence']>=0.7])} @>=0.7) gen {dt:.0f}s", flush=True)
        del rules, fi_out
print("Artifacts written under artifacts/association/<chip>/")
''')

code('''# ---- comparison tables ----------------------------------------------------------
rows = []
for chip in CHIPS:
    for ms in MIN_SUPP:
        for algo in ["apriori", "fpgrowth"]:
            fi = itemset_results[(chip, ms, algo)]["df"]
            sup = fi["support"]
            rows.append({
                "chip": chip, "algorithm": algo, "min_support": ms, "max_len": MAX_LEN,
                "n_itemsets": len(fi), "mean_itemset_support": round(float(sup.mean()), 4),
                "max_itemset_support": round(float(sup.max()), 4),
                "time_s": round(itemset_results[(chip, ms, algo)]["time"], 2),
            })
itemset_cmp = pd.DataFrame(rows)
display(itemset_cmp)

rule_rows = []
for chip in CHIPS:
    for ms in MIN_SUPP:
        for conf in MIN_CONFS:
            R = rule_results[(chip, ms, conf)]
            rule_rows.append({
                "chip": chip, "min_support": ms, "min_confidence": conf,
                "n_rules": len(R),
                "mean_support": round(float(R["support"].mean()), 4),
                "mean_confidence": round(float(R["confidence"].mean()), 4),
                "mean_lift": round(float(R["lift"].mean()), 3),
                "max_lift": round(float(R["lift"].max()), 2),
            })
rule_cmp = pd.DataFrame(rule_rows)
display(rule_cmp)
itemset_cmp.to_csv(ART_DIR / "comparisons" / "itemset_comparison.csv", index=False)
rule_cmp.to_csv(ART_DIR / "comparisons" / "rule_comparison.csv", index=False)
print("Comparison tables saved to artifacts/association/comparisons/")
''')

md('''## Top rules per chip (reference configuration: `min_support=0.02`, `min_confidence=0.5`)

Selection rationale: 0.02 keeps rule counts interpretable while retaining low-frequency
patterns; 0.5 is the primary confidence floor. Rules are ranked by **lift**; trivial
self-pairs and rules with identical antecedent/consequent are excluded by construction
(mlxtend generates only proper rules).''')

code('''REF_MS, REF_CONF = 0.02, 0.5
top_rules_all = {}
for chip in CHIPS:
    R = rule_results[(chip, REF_MS, REF_CONF)].copy()
    R = R.sort_values("lift", ascending=False).head(10)
    top_rules_all[chip] = R
    print(f"\\n===== {chip} — top 10 rules by lift (ms={REF_MS}, conf>={REF_CONF}) =====")
    display(R[["antecedents", "consequents", "support", "confidence", "lift"]])
    R.to_csv(ART_DIR / chip.lower() / "top10_rules_reference.csv", index=False)
''')

md('''## Plain-English interpretations

<!-- INTERPRETATIONS -->

*Filled after inspecting the actual top rules — see report.*''')

code('''# ---- scenario sensitivity (ISAC_V2 only; scenarios differ only there) --------------
# Reference config: ms=0.02, rules conf>=0.5
SCEN_MS = 0.02
def rule_set_key(R):
    return set(R["rule_id"])

scenario_rules = {}
for scen in ["A", "B", "C"]:
    oh = scenario_filter(TX["ISAC_V2"], scen, "ISAC_V2")
    fi, dt = mine("fpgrowth", oh, SCEN_MS)
    rules = association_rules(fi, metric="confidence", min_threshold=0.5)
    rules["antecedents"] = rules["antecedents"].apply(lambda s: ",".join(sorted(s)))
    rules["consequents"] = rules["consequents"].apply(lambda s: ",".join(sorted(s)))
    rules["rule_id"] = rules["antecedents"] + " -> " + rules["consequents"]
    scenario_rules[scen] = rules
    print(f"Scenario {scen}: {oh.shape[0]} transactions, {len(fi)} itemsets, "
          f"{len(rules)} rules (ms={SCEN_MS})", flush=True)

def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 1.0

print("\\nScenario stability (ISAC_V2, ms=0.02, conf>=0.5):")
sets = {s: rule_set_key(r) for s, r in scenario_rules.items()}
for pair in [("A","B"),("A","C"),("B","C")]:
    print(f"  {pair[0]} vs {pair[1]}: shared={len(sets[pair[0]] & sets[pair[1]])} "
          f"Jaccard={jaccard(sets[pair[0]], sets[pair[1]]):.4f}")

# metric drift on shared rules
A = scenario_rules["A"].set_index("rule_id")
B = scenario_rules["B"].set_index("rule_id")
C = scenario_rules["C"].set_index("rule_id")
shared_AB = A.index.intersection(B.index)
drift = pd.DataFrame({
    "mean_dSupport_AB": (B.loc[shared_AB, "support"] - A.loc[shared_AB, "support"]).abs().mean(),
    "mean_dConfidence_AB": (B.loc[shared_AB, "confidence"] - A.loc[shared_AB, "confidence"]).abs().mean(),
    "mean_dLift_AB": (B.loc[shared_AB, "lift"] - A.loc[shared_AB, "lift"]).abs().mean(),
}, index=[0])
display(drift)
''')

md('''## Common-allergen analysis (91 allergens shared by all chips)

Each chip re-mined on the common panel only — panels now identical, chips still separate.
Same grid (`min_support` 0.01/0.02/0.05, `max_len=4`), complete-case transactions.''')

code('''common_allergens = sorted(set(panel_cols["ISAC_V1"]) & set(panel_cols["ISAC_V2"]) &
                            set(panel_cols["ALEX"]))
print(f"Common allergens: {len(common_allergens)}")

common_results = {}
for chip in CHIPS:
    M = binary[chip]
    feat = [c for c in common_allergens if c in M.columns]
    oh, _ = build_transactions(M, feat, mode="complete")
    for ms in MIN_SUPP:
        for algo in ["apriori", "fpgrowth"]:
            fi, dt = mine(algo, oh, ms)
            common_results[(chip, ms, algo)] = {"df": fi, "time": dt}
        # rules once
        fi = common_results[(chip, ms, "fpgrowth")]["df"]
        rules = association_rules(fi, metric="confidence", min_threshold=0.5)
        rules["antecedents"] = rules["antecedents"].apply(lambda s: ",".join(sorted(s)))
        rules["consequents"] = rules["consequents"].apply(lambda s: ",".join(sorted(s)))
        rules["rule_id"] = rules["antecedents"] + " -> " + rules["consequents"]
        outdir = ART_DIR / "common_allergens" / chip.lower()
        outdir.mkdir(parents=True, exist_ok=True)
        safe = str(ms).replace(".", "p")
        rules.to_parquet(outdir / f"rules_minsup{safe}_conf0p5.parquet", index=False)
        rules[rules["confidence"] >= 0.7].to_parquet(
            outdir / f"rules_minsup{safe}_conf0p7.parquet", index=False)
        print(f"common {chip} ms={ms}: {len(fi)} itemsets, {len(rules)} rules", flush=True)

# cross-chip rule overlap at reference config
ref = {}
for chip in CHIPS:
    fi = common_results[(chip, SCEN_MS, "fpgrowth")]["df"]
    rules = association_rules(fi, metric="confidence", min_threshold=0.5)
    rules["rule_id"] = rules["antecedents"].apply(lambda s: ",".join(sorted(s))) + " -> " + \\
                      rules["consequents"].apply(lambda s: ",".join(sorted(s)))
    ref[chip] = set(rules["rule_id"])
for a, b in [("ISAC_V1","ISAC_V2"),("ISAC_V1","ALEX"),("ISAC_V2","ALEX")]:
    inter = ref[a] & ref[b]
    print(f"common-panel rule overlap {a} vs {b}: shared={len(inter)} "
          f"Jaccard={len(inter)/len(ref[a]|ref[b]):.4f} (|A|={len(ref[a])}, |B|={len(ref[b])})")
''')

md('''## Incomplete-transaction sensitivity (recorded-only)

Headline experiments use complete-case transactions (36 `-1` patients excluded).
Here we test the alternative: keep **every** patient and build each transaction from
recorded measurements only (`binary == 1`). For the 36 patients with `-1` cells, an
unknown measurement simply cannot appear as an item — it is **not** treated as
negative, but it is also indistinguishable from a non-item inside the transaction.
This can only *add* transactions (ISAC_V1: +1, ISAC_V2: +35; ALEX unchanged), so we
compare rule sets at the reference config (`ms=0.02`, rules `conf>=0.5`).''')

code('''# ---- recorded-only sensitivity ----------------------------------------------------
SENS_MS = 0.02
sens_rows = []
for chip in ["ISAC_V1", "ISAC_V2"]:
    feat = panel_cols[chip]
    oh_rec, _ = build_transactions(binary[chip], feat, mode="recorded")
    oh_cmp = TX[chip]  # complete-case Scenario A
    n_added = oh_rec.shape[0] - oh_cmp.shape[0]
    # mine both algorithms on recorded-only
    fi_a, t_a = mine("apriori", oh_rec, SENS_MS)
    fi_f, t_f = mine("fpgrowth", oh_rec, SENS_MS)
    same = set(fi_a["itemsets"]) == set(fi_f["itemsets"])
    rules = association_rules(fi_f, metric="confidence", min_threshold=0.5)
    rules["antecedents"] = rules["antecedents"].apply(lambda s: ",".join(sorted(s)))
    rules["consequents"] = rules["consequents"].apply(lambda s: ",".join(sorted(s)))
    rules["rule_id"] = rules["antecedents"] + " -> " + rules["consequents"]
    rec_keys = set(rules["rule_id"])
    # compare with complete-case reference rules
    cmp_keys = set(rule_results[(chip, SENS_MS, 0.5)]["rule_id"])
    shared = rec_keys & cmp_keys
    jac = len(shared) / len(rec_keys | cmp_keys)
    # metric drift on shared rules
    A = rule_results[(chip, SENS_MS, 0.5)].set_index("rule_id")
    B = rules.set_index("rule_id")
    shared_list = sorted(shared)
    drift_sup = float((B.loc[shared_list, "support"] - A.loc[shared_list, "support"]).abs().mean())
    drift_conf = float((B.loc[shared_list, "confidence"] - A.loc[shared_list, "confidence"]).abs().mean())
    drift_lift = float((B.loc[shared_list, "lift"] - A.loc[shared_list, "lift"]).abs().mean())
    sens_rows.append({
        "chip": chip, "complete_tx": oh_cmp.shape[0], "recorded_tx": oh_rec.shape[0],
        "added_tx": n_added, "algo_itemsets_identical": same,
        "rules_complete": len(cmp_keys), "rules_recorded": len(rec_keys),
        "shared_rules": len(shared), "jaccard": round(jac, 4),
        "mean_abs_dSupport": round(drift_sup, 5),
        "mean_abs_dConfidence": round(drift_conf, 5),
        "mean_abs_dLift": round(drift_lift, 4),
    })
    print(f"{chip}: complete={oh_cmp.shape[0]} recorded={oh_rec.shape[0]} (+{n_added}) | "
          f"rules {len(cmp_keys)} vs {len(rec_keys)} | shared={len(shared)} "
          f"Jaccard={jac:.4f} | algo_identical={same}", flush=True)
sens_df = pd.DataFrame(sens_rows)
display(sens_df)
sens_df.to_csv(ART_DIR / "comparisons" / "recorded_vs_complete_sensitivity.csv", index=False)
print("ALEX: recorded-only == complete-case (no -1 cells) — not re-run.")
''')

code('''# ---- visualizations ----------------------------------------------------------------
# 1. itemset counts by algorithm & minsup (per chip)
fig, axes = plt.subplots(1, 3, figsize=(15, 4), sharey=False)
for ax, chip in zip(axes, CHIPS):
    for algo, color in [("apriori", "#334e68"), ("fpgrowth", "#9fb3c8")]:
        counts = [len(itemset_results[(chip, ms, algo)]["df"]) for ms in MIN_SUPP]
        ax.plot([str(m) for m in MIN_SUPP], counts, "o-", color=color, label=algo)
    ax.set_title(f"{chip} — frequent itemsets")
    ax.set_xlabel("min_support"); ax.set_ylabel("itemsets"); ax.legend()
fig.suptitle("Frequent itemsets by algorithm and min_support (max_len=4)", y=1.03)
fig.tight_layout(); plt.show()

# 2. rule counts by minsup & conf
fig, axes = plt.subplots(1, 3, figsize=(15, 4), sharey=False)
for ax, chip in zip(axes, CHIPS):
    for conf, color in [(0.5, "#334e68"), (0.7, "#c0392b")]:
        counts = [len(rule_results[(chip, ms, conf)]) for ms in MIN_SUPP]
        ax.plot([str(m) for m in MIN_SUPP], counts, "o-", color=color, label=f"conf>={conf}")
    ax.set_yscale("log"); ax.set_title(f"{chip} — association rules")
    ax.set_xlabel("min_support"); ax.set_ylabel("rules (log)"); ax.legend()
fig.suptitle("Rule counts by min_support and min_confidence", y=1.03)
fig.tight_layout(); plt.show()

# 3. runtime comparison
rt = itemset_cmp.pivot_table(index=["chip","min_support"], columns="algorithm", values="time_s")
rt.plot(kind="bar", figsize=(10,4), color=["#334e68","#9fb3c8"])
plt.title("Itemset mining runtime (s) — Apriori vs FP-Growth")
plt.ylabel("seconds"); plt.xlabel(""); plt.xticks(rotation=45, ha="right"); plt.tight_layout(); plt.show()

# 4. lift distribution (reference config)
fig, axes = plt.subplots(1, 3, figsize=(15, 4), sharey=False)
for ax, chip in zip(axes, CHIPS):
    R = rule_results[(chip, REF_MS, REF_CONF)]
    lifts = R["lift"].clip(upper=R["lift"].quantile(0.99))
    ax.hist(lifts, bins=50, color="#334e68", edgecolor="white", linewidth=0.3)
    ax.set_title(f"{chip} — lift distribution (p99 clip)")
    ax.set_xlabel("lift"); ax.set_ylabel("rules")
fig.suptitle(f"Lift distribution at ms={REF_MS}, conf>={REF_CONF}", y=1.03)
fig.tight_layout(); plt.show()

# 5. scenario stability bar
stab = {"A vs B": jaccard(sets["A"], sets["B"]), "A vs C": jaccard(sets["A"], sets["C"]),
        "B vs C": jaccard(sets["B"], sets["C"])}
pd.Series(stab).plot(kind="bar", figsize=(5,3), color="#334e68")
plt.title("ISAC_V2 rule-set Jaccard similarity across scenarios")
plt.ylabel("Jaccard"); plt.xticks(rotation=0); plt.tight_layout(); plt.show()
''')

md('''## Artifacts

All outputs are under `artifacts/association/`:

```
artifacts/association/
├── isac_v1/      itemsets_minsup*.parquet, rules_minsup*_conf*.parquet, top10_rules_reference.csv
├── isac_v2/      (same)
├── alex/         (same)
├── common_allergens/<chip>/   rules_minsup*_conf*.parquet
└── comparisons/   itemset_comparison.csv, rule_comparison.csv
```

Parquet chosen over CSV because rule tables reach millions of rows.''')

md('''## Limitations

- `max_len=4` truncates larger itemsets — rules involving ≥3 antecedent items partially covered.
- Complete-case headline drops 36 patients (0.8%); recorded-only sensitivity treats `-1`
  cells as non-items (documented caveat).
- Empty transactions (incl. the 37 identical profiles) dilute support denominators.
- Lift/confidence describe co-occurrence in this dataset only — no causal or diagnostic claims.''')

nb = {
    "nbformat": 4, "nbformat_minor": 5,
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.13"},
    },
    "cells": cells,
}
NB_PATH.write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {NB_PATH} with {len(cells)} cells")
