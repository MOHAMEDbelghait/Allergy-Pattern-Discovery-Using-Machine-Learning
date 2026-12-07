"""Tests for the ACC preprocessing pipeline on a tiny hand-made frame (no real data)."""

import numpy as np
import pandas as pd
import pytest

from app.preprocessing.allergen_pipeline import (
    binarize,
    clean_allergens,
    encode_multi_code,
    run_pipeline,
)


def _toy_raw() -> pd.DataFrame:
    # Mirrors the raw layout: clinical columns, then allergens starting at Act_d_1.
    # ALEX measures Ole_e_7_RUO; ISAC does not (empty string = not measured).
    return pd.DataFrame({
        "Patient_ID": ["P1", "P2", "P3", "P4"],
        "Chip_Type": ["ISAC_V1", "ISAC_V1", "ALEX", "ALEX"],
        "Age": ["30", "", "150", "8"],
        "Gender": ["1", "0", "", "1"],
        "Blood_Month_sample": ["1", "6", "", "12"],
        "French_Residence_Department": ["d1"] * 4,
        "French_Region": ["regionA"] * 4,
        "Rural_or_urban_area": ["1", "9", "0", "9"],
        "Sensitization": ["1", "0", "1", "1"],
        "Treatment_of_rhinitis": ["1,3", "9", "0", "2"],
        "Treatment_of_athsma": ["0", "2, 5", "9", "1"],
        "Age_of_onsets": ["9", "2", "9", "1"],
        "Skin_Symptoms": ["1", "9", "0", "1"],
        "General_cofactors": ["0", "0", "10", "1, 6"],
        "Treatment_of_atopic_dematitis": ["9", "0", "1", "0"],
        "Act_d_1": ["0", "0,3", "1,5", "-1"],
        "Ole_e_7": ["2,0", "0", "", ""],
        "Ole_e_7_RUO": ["", "", "0,5", "0"],
    })


def test_minus_one_is_unknown_not_negative():
    ige, stats = clean_allergens(_toy_raw())
    assert stats["n_minus1_cells"] == 1
    assert np.isnan(ige.loc["P4", "Act_d_1"])


def test_positive_rule_is_strictly_greater_than_threshold():
    ige, _ = clean_allergens(_toy_raw())
    pos = binarize(ige)
    assert pos.loc["P2", "Act_d_1"] == False  # exactly 0.3 -> not positive  # noqa: E712
    assert pos.loc["P3", "Act_d_1"] == True  # noqa: E712
    assert pd.isna(pos.loc["P4", "Act_d_1"])   # unknown stays unknown


def test_duplicate_molecules_are_merged_across_chips():
    ige, _ = clean_allergens(_toy_raw())
    assert "Ole_e_7_RUO" not in ige.columns
    assert ige.loc["P1", "Ole_e_7"] == pytest.approx(2.0)
    assert ige.loc["P3", "Ole_e_7"] == pytest.approx(0.5)


def test_multi_code_cells_are_split_not_parsed_as_decimals():
    enc = encode_multi_code(pd.Series(["1,3", "9", "0", "2, 5"]), "T")
    assert enc.loc[0, "T__1"] == 1 and enc.loc[0, "T__3"] == 1
    assert enc.loc[3, "T__2"] == 1 and enc.loc[3, "T__5"] == 1
    assert enc.loc[1, "T__unknown"] == 1 and np.isnan(enc.loc[1, "T__1"])
    assert enc.loc[2, "T__1"] == 0


def test_pipeline_outputs_are_consistent():
    res = run_pipeline(_toy_raw())
    # Ole_e_7 is measured on both chips after merging -> common
    assert set(res.common_allergens) == {"Act_d_1", "Ole_e_7"}
    # P4 has an unknown cell -> dropped from complete-case transactions, never read as False
    assert "P4" not in res.transactions["common"].index
    assert res.transactions["common"].dtypes.eq(bool).all()
    # clustering matrix has no missing values and only sensitized, complete patients
    assert not res.x_cluster.isna().any().any()
    assert "P4" not in res.x_cluster.index
    assert res.clinical["Age"].max() <= 100
