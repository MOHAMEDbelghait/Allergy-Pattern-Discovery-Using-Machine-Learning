"""API tests: health, datasets, empty states. No ML results fabricated."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    resp = client.get("/api/health")
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "ok"
    assert "version" in body


def test_datasets_lists_synthetic_fixture():
    resp = client.get("/api/datasets")
    assert resp.status_code == 200
    datasets = resp.json()
    assert isinstance(datasets, list)
    synthetic = [d for d in datasets if d["name"] == "synthetic_allergy_panel"]
    assert synthetic, "synthetic fixture should be discovered"
    assert synthetic[0]["is_synthetic"] is True


def test_overview_returns_stats():
    resp = client.get("/api/overview")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total_datasets"] >= 1
    assert body["datasets"]


def test_association_rules_empty_state():
    resp = client.get("/api/association/rules")
    assert resp.status_code == 200
    body = resp.json()
    # Either rules exist from real experiments or an explicit empty state.
    assert "rules" in body and "total" in body
    if body["total"] == 0:
        assert body["empty_state"] is not None


def test_experiments_endpoint():
    resp = client.get("/api/experiments")
    assert resp.status_code == 200
    body = resp.json()
    assert "experiments" in body and "total" in body
