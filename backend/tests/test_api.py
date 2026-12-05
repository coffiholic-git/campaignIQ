"""Runs against a real PostgreSQL database. WARNING: it drops all tables in TEST_DATABASE_URL."""
import os

import pytest

url = os.environ.get("TEST_DATABASE_URL")
if not url:
    pytest.skip("set TEST_DATABASE_URL to a throwaway database", allow_module_level=True)
os.environ.update(DATABASE_URL=url, GROQ_API_KEY="")

import httpx
from fastapi.testclient import TestClient

from app import llm
from app.config import settings
from app.database import Base, engine
from app.main import app


@pytest.fixture
def client():
    with engine.begin() as conn:
        conn.exec_driver_sql("DROP TABLE IF EXISTS campaign_metrics, campaigns, customers, users CASCADE")
    with TestClient(app, base_url="http://localhost") as c:
        yield c


CAMPAIGN = {"name": "C1", "channel": "email", "budget": 1000, "start_date": "2026-11-01"}
METRIC = {"day": "2026-11-02", "impressions": 1000, "clicks": 50, "conversions": 5, "spend": 200, "revenue": 500}


def test_no_login_needed_and_foreign_host_rejected(client):
    assert client.get("/api/dashboard").status_code == 200
    assert client.get("/api/campaigns").json() == []
    assert client.get("/api/dashboard", headers={"Host": "evil.example"}).status_code == 400


def test_campaign_metrics(client):
    cid = client.post("/api/campaigns", json=CAMPAIGN).json()["id"]
    other = client.post("/api/campaigns", json=CAMPAIGN).json()["id"]
    path = f"/api/campaigns/{cid}"
    client.put(f"{path}/metrics", json=METRIC)
    client.put(f"{path}/metrics", json=METRIC)  # same day replaces, not duplicates
    t = client.get("/api/dashboard").json()["totals"]
    assert (t["impressions"], t["ctr"], t["conversion_rate"], t["cpc"], t["cpa"], t["roi"]) == (1000, 5, 10, 4, 40, 150)
    assert client.get(path).json()["totals"]["revenue"] == 500
    assert client.get(f"/api/campaigns/{other}").json()["totals"]["revenue"] == 0
    assert client.delete(path).status_code == 204
    assert client.get(path).status_code == 404
    assert client.get("/api/dashboard").json()["totals"]["spend"] == 0


def test_validation(client):
    assert client.post("/api/campaigns", json={**CAMPAIGN, "end_date": "2026-10-01"}).status_code == 422
    cid = client.post("/api/campaigns", json=CAMPAIGN).json()["id"]
    assert client.put(f"/api/campaigns/{cid}/metrics", json={**METRIC, "clicks": 2000}).status_code == 422


def test_customers(client):
    body = {"name": "Asha", "email": "asha@example.com"}
    cid = client.post("/api/customers", json=body).json()["id"]
    assert client.post("/api/customers", json={**body, "email": "ASHA@example.com"}).status_code == 409
    assert client.get("/api/customers?search=ASH").json()["total"] == 1
    assert client.get("/api/customers?search=%25").json()["total"] == 0
    assert client.put(f"/api/customers/{cid}", json={**body, "company": "X"}).json()["company"] == "X"
    assert client.delete(f"/api/customers/{cid}").status_code == 204


def test_ai(client, monkeypatch):
    brief = {"content_type": "email", "product": "Notebook", "audience": "Students"}
    assert client.post("/api/ai/content", json=brief).status_code == 503

    def fake_post(url, **kw):
        assert kw["json"]["model"] == settings.groq_model
        return httpx.Response(200, json={"choices": [{"message": {"content": "Hello"}}]},
                              request=httpx.Request("POST", url))

    monkeypatch.setattr(settings, "groq_api_key", "test-key")
    monkeypatch.setattr(llm.httpx, "post", fake_post)
    assert client.post("/api/ai/content", json=brief).json() == {"content": "Hello"}
    cid = client.post("/api/campaigns", json=CAMPAIGN).json()["id"]
    path = f"/api/ai/campaigns/{cid}/insights"
    assert client.post(path).status_code == 400
    client.put(f"/api/campaigns/{cid}/metrics", json=METRIC)
    assert client.post(path).json() == {"insights": "Hello"}
    monkeypatch.setattr(llm.httpx, "post",
                        lambda url, **kw: httpx.Response(429, request=httpx.Request("POST", url)))
    assert client.post("/api/ai/content", json=brief).status_code == 429


def test_bad_values_are_not_server_errors(client):
    assert client.get("/api/campaigns/99999999999").status_code == 422
    assert client.get("/api/customers?search=%00").status_code == 422
    assert client.post("/api/campaigns", json={**CAMPAIGN, "name": "a\u0000b"}).status_code == 422


@pytest.mark.parametrize("finish, content, status", [("stop", "Done", 200), ("length", "Partial", 200), ("length", "", 502)])
def test_ai_truncation(client, monkeypatch, finish, content, status):
    def fake_post(url, **kw):
        assert kw["json"]["reasoning_effort"] == "low"
        body = {"choices": [{"finish_reason": finish, "message": {"content": content}}]}
        return httpx.Response(200, json=body, request=httpx.Request("POST", url))

    monkeypatch.setattr(settings, "groq_api_key", "test-key")
    monkeypatch.setattr(settings, "groq_model", "openai/gpt-oss-120b")
    monkeypatch.setattr(llm.httpx, "post", fake_post)
    r = client.post("/api/ai/content", json={"content_type": "email", "product": "Pen", "audience": "Students"})
    assert r.status_code == status
    if status == 200:
        assert ("Cut off" in r.json()["content"]) == (finish == "length")
