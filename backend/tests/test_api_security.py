import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.security import _hits


@pytest.fixture
def client():
    _hits.clear()
    with TestClient(app) as c:
        yield c


def test_empty_body_is_rejected(client):
    resp = client.post("/api/emails", json={"sender": "a@b.com", "subject": "hi", "body": ""})
    assert resp.status_code == 422


def test_oversized_body_is_rejected(client):
    resp = client.post("/api/emails", json={"sender": "a@b.com", "subject": "hi", "body": "x" * 20_001})
    assert resp.status_code == 422


def test_valid_submission_is_accepted(client):
    resp = client.post("/api/emails", json={"sender": "a@b.com", "subject": "hi", "body": "Lunch Friday?"})
    assert resp.status_code == 201


def test_rate_limit_blocks_after_threshold(client):
    for _ in range(30):
        resp = client.post("/api/emails", json={"sender": "a@b.com", "subject": "hi", "body": "Lunch Friday?"})
        assert resp.status_code == 201
    blocked = client.post("/api/emails", json={"sender": "a@b.com", "subject": "hi", "body": "Lunch Friday?"})
    assert blocked.status_code == 429
