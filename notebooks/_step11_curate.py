"""Step 11 — save curated rule shortlists with cautious allergen naming."""
import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).parent.parent
ART = ROOT / "artifacts/association/final"
CUR = ROOT / "artifacts/final/curated_rules"
CUR.mkdir(parents=True, exist_ok=True)
CHIPS = ["isac_v1", "isac_v2", "alex"]

# WHO/IUIS-style genus mappings — ONLY unambiguous, well-established codes.
# Anything not listed stays as the raw code (no invented names).
GENUS = {
    "Der_p": "Dermatophagoides pteronyssinus (dust mite)",
    "Der_f": "Dermatophagoides farinae (dust mite)",
    "Phl_p": "Phleum pratense (timothy grass)",
    "Cyn_d": "Cynodon dactylon (Bermuda grass)",
    "Lol_p": "Lolium perenne (perennial ryegrass)",
    "Bet_v": "Betula verrucosa / pendula (birch)",
    "Aln_g": "Alnus glutinosa (common alder)",
    "Cor_a": "Corylus avellana (hazelnut)",
    "Ara_h": "Arachis hypogaea (peanut)",
    "Pru_p": "Prunus persica (peach)",
    "Jug_r": "Juglans regia (walnut)",
    "Fag_s": "Fagus sylvatica (beech)",
    "Ole_e": "Olea europaea (olive)",
    "Gly_m": "Glycine max (soybean)",
    "Dau_c": "Daucus carota (carrot)",
    "Cuc_m": "Cucumis melo (melon)",
    "Lit_s": "Litchi chinensis (lychee)",
    "Loc_m": "Locusta migratoria (migratory locust)",
    "Hom_g": "Homarus gammarus (European lobster)",
    "Fel_d": "Felis domesticus (cat)",
    "Can_f": "Canis familiaris (dog)",
    "Equ_c": "Equus caballus (horse)",
    "Bos_d": "Bos domesticus (cow)",
    "Bla_g": "Blattella germanica (German cockroach)",
    "Blo_t": "Blomia tropicalis (mite)",
    "Hev_b": "Hevea brasiliensis (natural rubber latex)",
    "Cry_j": "Cryptomeria japonica (Japanese cedar)",
    "Cup_a": "Cupressus spp. (cypress)",
    "Pla_a": "Platanus spp. (plane tree)",
    "Art_v": "Artemisia vulgaris (mugwort)",
}

def code_name(code):
    """'Der_p_2' -> 'Dermatophagoides pteronyssinus (dust mite) · Der p 2'."""
    base = code.rsplit("_", 1)[0] if code[-1].isdigit() or code.split("_")[-1].replace(".", "").isdigit() else code
    # handle isoforms like Cor_a_1.0401 -> genus Cor_a
    parts = code.split("_")
    genus = "_".join(parts[:2]) if len(parts) >= 2 else code
    iso = "_".join(parts[2:]) if len(parts) > 2 else ""
    if genus in GENUS:
        tag = iso.replace("_", " ")
        return f"{GENUS[genus]} · {genus.replace('_','.')} {tag}".strip()
    return ""

def annotate(side):
    codes = side.split(",")
    names = [code_name(c) for c in codes]
    mapped = sum(1 for n in names if n)
    plain = "; ".join(n if n else c for n, c in zip(names, codes))
    return plain, mapped == len(codes)

summary = {}
for chip in CHIPS:
    R = pd.read_parquet(ART / chip / "final_rules.parquet")
    E = R[(R["confidence"] < 0.99999) | (R["support_count"] >= 100)].copy()
    E = E[E["lift"] >= 1.5].copy()
    E["score"] = np.log1p(E["support_count"]) * np.log1p(E["lift"])
    E = E.sort_values("score", ascending=False)

    sel = []
    def items(r):
        return set(r["antecedents"].split(",")) | set(r["consequents"].split(","))
    for _, r in E.iterrows():
        u = items(r)
        if any(len(u & items(s)) / len(u | items(s)) >= 0.5 for s in sel):
            continue
        sel.append(r)
        if len(sel) >= 20:
            break
    S = pd.DataFrame(sel).reset_index(drop=True)

    a_plain, a_full = [], []
    c_plain, c_full = [], []
    for _, r in S.iterrows():
        ap, af = annotate(r["antecedents"]); cp, cf = annotate(r["consequents"])
        a_plain.append(ap); a_full.append(af); c_plain.append(cp); c_full.append(cf)
    S.insert(1, "antecedents_named", a_plain)
    S.insert(3, "consequents_named", c_plain)
    S["all_names_mapped"] = [x and y for x, y in zip(a_full, c_full)]
    cols = ["antecedents", "antecedents_named", "consequents", "consequents_named",
            "support", "confidence", "lift", "leverage", "conviction",
            "support_count", "all_names_mapped"]
    S[cols].to_csv(CUR / f"{chip}_curated_rules.csv", index=False)
    summary[chip] = {"n": len(S), "fully_mapped": int(S["all_names_mapped"].sum()),
                     "conf_range": [float(S["confidence"].min()), float(S["confidence"].max())],
                     "count_range": [int(S["support_count"].min()), int(S["support_count"].max())],
                     "lift_range": [float(S["lift"].min()), float(S["lift"].max())]}
    print(chip, summary[chip])

(CUR / "curation_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
print("saved to", CUR)
