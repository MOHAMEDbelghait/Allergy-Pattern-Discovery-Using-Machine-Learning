"""Step 10 — rule selection, small-support filtering, inverse dedup, final artifacts."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent.parent
FINAL = ROOT / "artifacts/association/final"
CHIPS = ["isac_v1", "isac_v2", "alex"]
MIN_COUNT = 10  # rules must be supported by >=10 patients in the final set

summary_rows = []
selection = {}

for chip in CHIPS:
    n_tx = {"isac_v1": 2350, "isac_v2": 746, "alex": 1139}[chip]
    chip_summary = {}
    for ms in ["0.02", "0.05"]:
        for conf in ["0.5", "0.7"]:
            R = pd.read_parquet(FINAL / chip /
                f"rules_ms{ms.replace('.','p')}_conf{conf.replace('.','p')}.parquet")
            chip_summary[(ms, conf)] = {
                "n_rules": len(R),
                "n_count_ge10": int((R["support_count"] >= MIN_COUNT).sum()),
                "mean_lift": round(float(R["lift"].mean()), 3),
                "median_lift": round(float(R["lift"].median()), 3),
                "mean_conf": round(float(R["confidence"].mean()), 4),
                "mean_leverage": round(float(R["leverage"].mean()), 5),
                "max_conviction": round(float(R["conviction"].max()), 1),
                "min_support_count": int(R["support_count"].min()),
            }
            summary_rows.append({"chip": chip.upper(), "min_support": float(ms),
                                 "min_confidence": float(conf), **chip_summary[(ms, conf)]})
    # ---- selection: prefer ms=0.05 + conf=0.7 (precision-oriented final set) ------
    sel_ms, sel_conf = "0.05", "0.7"
    R = pd.read_parquet(FINAL / chip /
        f"rules_ms{sel_ms.replace('.','p')}_conf{sel_conf.replace('.','p')}.parquet")
    R = R[R["support_count"] >= MIN_COUNT].copy()
    # ---- inverse dedup: for each rule keep the higher-confidence direction --------
    R["_inv_key"] = R["consequents"] + " -> " + R["antecedents"]
    R["_key"] = R["antecedents"] + " -> " + R["consequents"]
    # canonical pair id: unordered {antecedent-set, consequent-set}
    R["_pair"] = R.apply(lambda r: "|".join(sorted([r["antecedents"], r["consequents"]])), axis=1)
    # within each _pair group keep max confidence (then max lift)
    R = R.sort_values(["confidence", "lift"], ascending=[False, False])
    R = R.drop_duplicates(subset=["_pair"], keep="first").drop(columns=["_pair", "_inv_key", "_key"])
    R = R.sort_values(["lift", "support"], ascending=[False, False])
    out = FINAL / chip / "final_rules.parquet"
    R.to_parquet(out, index=False)
    selection[chip] = {
        "selected_config": {"min_support": float(sel_ms), "min_confidence": float(sel_conf),
                            "max_len": 4, "algorithm": "apriori==fpgrowth (verified identical)"},
        "min_support_count": MIN_COUNT,
        "n_rules_before_filter_dedup": int(chip_summary[(sel_ms, sel_conf)]["n_rules"]),
        "n_rules_final": len(R),
        "rationale": ("ms=0.05/conf=0.7 gives the most conservative high-confidence rule set; "
                      "rules then filtered to >=10 supporting patients and inverse "
                      "representations deduplicated (higher-confidence direction kept)."),
    }
    print(f"{chip}: config table -> {chip_summary}")
    print(f"   final: {len(R)} rules (from {chip_summary[(sel_ms, sel_conf)]['n_rules']} "
          f"@ conf0.7, {chip_summary[(sel_ms, sel_conf)]['n_count_ge10']} with >=10 patients)")

pd.DataFrame(summary_rows).to_csv(FINAL / "config_summary.csv", index=False)
(FINAL / "selection.json").write_text(json.dumps(selection, indent=2), encoding="utf-8")
print("\nsaved:", FINAL)
