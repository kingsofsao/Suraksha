import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_start_then_status_shows_running(client):
    resp = client.post("/api/simulation/start", json={"interval_seconds": 60})
    assert resp.status_code == 200
    status = client.get("/api/simulation/status").json()
    assert status["running"] is True
    client.post("/api/simulation/stop")


def test_start_twice_returns_409(client):
    client.post("/api/simulation/start", json={"interval_seconds": 60})
    resp = client.post("/api/simulation/start", json={"interval_seconds": 60})
    assert resp.status_code == 409
    client.post("/api/simulation/stop")


def test_stop_when_not_running_returns_409(client):
    resp = client.post("/api/simulation/stop")
    assert resp.status_code == 409


def test_stop_after_start_returns_running_false(client):
    client.post("/api/simulation/start", json={"interval_seconds": 60})
    client.post("/api/simulation/stop")
    status = client.get("/api/simulation/status").json()
    assert status["running"] is False
