import pytest
from fastapi.testclient import TestClient

from services.api_gateway.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["success"] is True


def test_version():
    r = client.get("/v1/version")
    assert r.status_code == 200
    data = r.json()
    assert data["success"] is True
    assert data["data"]["product"] == "FIOS"


def test_calendar_events():
    r = client.get("/v1/calendar/events")
    assert r.status_code == 200
    data = r.json()
    assert data["success"] is True
    assert len(data["data"]) > 0


def test_agents_registry():
    r = client.get("/v1/agents")
    assert r.status_code == 200
    agents = r.json()["data"]
    assert any(a["name"] == "Chief Intelligence Officer" for a in agents)


def test_dashboard():
    r = client.get("/v1/dashboard")
    assert r.status_code == 200
    data = r.json()["data"]
    assert "market_summary" in data
    assert "top_events_today" in data
