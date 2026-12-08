"""Tests for the approved association-results endpoints.

Verifies that served rule metrics match the Step-11 curated CSV artifacts
exactly, that chips stay separated, and that invalid inputs are rejected.
"""

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)

CHIPS = ["isac_v1", "isac_v2", "alex"]


def test_chips_endpoint():
    resp = client.get("/api/chips")
    assert resp.status_code == 200
    body = resp.json()
    assert set(body["chips"].keys()) == set(CHIPS)
    for stats in body["chips"].values():
        assert stats["positivity_threshold"] == 0.3
        assert stats["transactions_used"] > 0


def test_summary_endpoint():
    resp = client.get("/api/association/summary")
    assert resp.status_code == 200
    body = resp.json()
    assert set(body["chips"].keys()) == set(CHIPS)
    assert "disclaimer" in body and "co-occurrence" in body["disclaimer"]
    for s in body["chips"].values():
        assert s["n_curated_rules"] == 20
        assert s["min_support"] == 0.05
        assert s["min_confidence"] == 0.7


def test_comparison_endpoint():
    resp = client.get("/api/association/comparison")
    assert resp.status_code == 200
    body = resp.json()
    assert body["itemsets"] and body["rules"]
    algos = {r["algorithm"] for r in body["itemsets"]}
    assert algos == {"apriori", "fpgrowth"}


def test_curated_rules_per_chip():
    for chip in CHIPS:
        resp = client.get("/api/association/rules", params={"chip": chip})
        assert resp.status_code == 200
        body = resp.json()
        assert body["total"] == 20
        assert all(r["chip"] == chip for r in body["rules"])
        assert all(r["scope"] == "curated" for r in body["rules"])


def test_curated_metrics_match_csv():
    """Served metrics must equal the approved curated CSV artifacts."""
    for chip in CHIPS:
        csv = pd.read_csv(f"../artifacts/final/curated_rules/{chip}_curated_rules.csv")
        resp = client.get("/api/association/rules", params={"chip": chip, "limit": 50})
        assert resp.status_code == 200
        served = {r["rule_id"]: r for r in resp.json()["rules"]}
        assert len(served) == len(csv)
        for _, row in csv.iterrows():
            rid = f"{row['antecedents']} -> {row['consequents']}"
            rule = served[rid]
            assert rule["support"] == pytest.approx(row["support"], abs=1e-12)
            assert rule["confidence"] == pytest.approx(row["confidence"], abs=1e-12)
            assert rule["lift"] == pytest.approx(row["lift"], abs=1e-9)
            assert rule["support_count"] == int(row["support_count"])


def test_rule_filters():
    resp = client.get(
        "/api/association/rules",
        params={"min_confidence": 0.9, "min_lift": 10.0},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] <= 60
    for r in body["rules"]:
        assert r["confidence"] >= 0.9
        assert r["lift"] >= 10.0


def test_allergen_search():
    resp = client.get("/api/association/rules", params={"allergen": "Der_p"})
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] > 0
    for r in body["rules"]:
        codes = r["antecedents"] + r["consequents"]
        assert any("der_p" in c.lower() for c in codes)


def test_empty_results_not_error():
    resp = client.get(
        "/api/association/rules",
        params={"min_confidence": 1.0, "min_lift": 1000.0},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["rules"] == [] and body["total"] == 0


def test_invalid_chip_rejected():
    resp = client.get("/api/association/rules", params={"chip": "not_a_chip"})
    assert resp.status_code == 422


def test_invalid_filter_ranges_rejected():
    assert client.get("/api/association/rules", params={"min_confidence": 1.5}).status_code == 422
    assert client.get("/api/association/rules", params={"min_support": -0.1}).status_code == 422
    assert client.get("/api/association/rules", params={"limit": 0}).status_code == 422
    assert client.get("/api/association/rules", params={"scope": "bogus"}).status_code == 422


def test_rule_detail_found_and_missing():
    listing = client.get("/api/association/rules", params={"chip": "isac_v1", "limit": 1}).json()
    rid = listing["rules"][0]["rule_id"]
    resp = client.get(
        "/api/association/rules/detail",
        params={"chip": "isac_v1", "rule_id": rid},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["rule"]["rule_id"] == rid
    assert body["metrics"]["support_count"] == body["rule"]["support_count"]

    missing = client.get(
        "/api/association/rules/detail",
        params={"chip": "isac_v1", "rule_id": "nonexistent -> rule"},
    )
    assert missing.status_code == 404


def test_full_scope_sample():
    resp = client.get(
        "/api/association/rules",
        params={"chip": "isac_v2", "scope": "full", "min_confidence": 0.9, "limit": 5},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] > 0
    for r in body["rules"]:
        assert r["scope"] == "full"
        assert r["chip"] == "isac_v2"
        assert r["confidence"] >= 0.9


def test_no_patient_ids_exposed():
    for endpoint in [
        "/api/chips",
        "/api/association/summary",
        "/api/association/comparison",
        "/api/association/rules?limit=10",
        "/api/association/allergens",
    ]:
        text = client.get(endpoint).text.lower()
        assert "patient_id" not in text
