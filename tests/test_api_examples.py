"""
API integration examples and smoke tests.
Run backend first: cd backend && uvicorn main:app --reload

pytest tests/test_api_examples.py -v
"""

import os

import pytest
import requests

BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

# Sample URLs for manual / CI testing (may fail if sites block scrapers)
SAMPLE_URLS = [
    "https://www.bbc.com/news/world",
    "https://www.reuters.com/world/",
]


@pytest.fixture(scope="module")
def client():
    return requests.Session()


def test_root(client):
    r = client.get(f"{BASE_URL}/", timeout=10)
    assert r.status_code == 200
    assert r.json()["message"] == "News AI Backend Running"


def test_health(client):
    r = client.get(f"{BASE_URL}/health", timeout=10)
    assert r.status_code == 200
    assert r.json()["status"] == "healthy"


@pytest.mark.integration
def test_analyze_invalid_url(client):
    r = client.post(
        f"{BASE_URL}/analyze",
        json={"url": "not-a-valid-url"},
        timeout=30,
    )
    assert r.status_code == 422


@pytest.mark.integration
@pytest.mark.slow
def test_analyze_sample(client):
    """Requires running backend and network access."""
    r = client.post(
        f"{BASE_URL}/analyze",
        json={"url": SAMPLE_URLS[0]},
        timeout=180,
    )
    if r.status_code != 200:
        pytest.skip(f"Scrape or model unavailable: {r.text}")
    data = r.json()
    assert "title" in data
    assert "sentiment" in data
    assert "label" in data["sentiment"]
    assert "bias" in data
    assert "level" in data["bias"]


@pytest.mark.integration
@pytest.mark.slow
def test_compare_sample(client):
    r = client.post(
        f"{BASE_URL}/compare",
        json={"urls": SAMPLE_URLS[:2]},
        timeout=300,
    )
    if r.status_code != 200:
        pytest.skip(f"Comparison unavailable: {r.text}")
    data = r.json()
    assert "articles" in data
    assert len(data["articles"]) >= 1
    assert "comparison" in data
