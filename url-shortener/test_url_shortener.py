from fastapi.testclient import TestClient
from main import app, DB_PATH
import os

client = TestClient(app)


def setup_function():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    from main import init_db
    init_db()


def test_shorten_url():
    response = client.post("/shorten?url=https://www.google.com")
    assert response.status_code == 200
    data = response.json()
    assert "short_url" in data
    assert "code" in data


def test_redirect():
    response = client.post("/shorten?url=https://www.github.com")
    code = response.json()["code"]

    response = client.get(f"/{code}", follow_redirects=False)
    assert response.status_code == 307


def test_duplicate_url_returns_same_code():
    url = "https://www.duplicate-test.com"
    r1 = client.post(f"/shorten?url={url}")
    r2 = client.post(f"/shorten?url={url}")
    assert r1.json()["code"] == r2.json()["code"]


def test_invalid_code_404():
    response = client.get("/nonexistent123")
    assert response.status_code == 404


def test_stats():
    response = client.post("/shorten?url=https://www.stats-test.com")
    code = response.json()["code"]

    stats = client.get(f"/stats/{code}")
    assert stats.status_code == 200
    assert stats.json()["original_url"] == "https://www.stats-test.com"