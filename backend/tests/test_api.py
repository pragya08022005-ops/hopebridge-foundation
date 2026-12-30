"""Run with: pytest  (uses TEST_DATABASE_URL and wipes that database)"""
import os

import pytest
from dotenv import load_dotenv
from sqlalchemy import make_url

load_dotenv()
TEST_URL = os.environ.get("TEST_DATABASE_URL", "")
if not (TEST_URL and (make_url(TEST_URL).database or "").endswith("_test")):
    raise RuntimeError("Set TEST_DATABASE_URL to a database whose name ends in _test")
os.environ["DATABASE_URL"] = TEST_URL  # must happen before importing the app
os.environ.setdefault("SECRET_KEY", "test-only-secret-key-with-at-least-32-characters")

from fastapi.testclient import TestClient  # noqa: E402

from app import models, rate_limit  # noqa: E402
from app.database import Base, SessionLocal, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.security import password_hasher  # noqa: E402
from scripts.init_db import seed  # noqa: E402

client = TestClient(app)
PASSWORD = "a-long-test-password"
VOLUNTEER = {"name": "Test Person", "email": "test@example.com", "phone": "+00 1234 567890",
             "interest": "Child education", "skills": "Teaching", "availability": "Weekends"}


@pytest.fixture(autouse=True)
def fresh_database():
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    rate_limit.hits.clear()
    with SessionLocal() as db:
        seed(db)
        for role in ("admin", "editor"):
            db.add(models.User(email=f"{role}@example.com", role=role, password_hash=password_hasher.hash(PASSWORD)))
        db.commit()


def login(role):
    r = client.post("/api/auth/login", data={"username": f"{role}@example.com", "password": PASSWORD})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def test_volunteer_is_saved():
    assert client.post("/api/volunteers", json=VOLUNTEER).status_code == 201
    assert client.get("/api/admin/volunteers", headers=login("admin")).json()[0]["name"] == "Test Person"


@pytest.mark.parametrize("change", [{"email": "bad"}, {"phone": "abc1234567"}, {"name": "   "},
                                    {"interest": "Other"}, {"extra": "field"}])
def test_bad_volunteer_is_rejected(change):
    assert client.post("/api/volunteers", json={**VOLUNTEER, **change}).status_code == 422


def test_contact():
    good = {"name": "Test Person", "email": "test@example.com", "message": "Hello, I have a question."}
    assert client.post("/api/contact", json=good).status_code == 201
    assert client.post("/api/contact", json={**good, "message": "short"}).status_code == 422


def test_public_content():
    assert len(client.get("/api/campaigns").json()) == 3
    assert len(client.get("/api/stats").json()["impactStats"]) == 4


def test_protection_and_roles():
    assert client.get("/api/admin/volunteers").status_code == 401
    assert client.get("/api/admin/volunteers", headers={"Authorization": "Bearer junk"}).status_code == 401
    assert client.get("/api/admin/volunteers", headers=login("editor")).status_code == 403
    wrong = client.post("/api/auth/login", data={"username": "admin@example.com", "password": "nope"})
    assert wrong.status_code == 401


def test_updates():
    headers = login("editor")
    r = client.patch("/api/admin/campaigns/1", json={"raised": 7500, "goals": ["New objective"]}, headers=headers)
    assert r.json()["raised"] == 7500 and r.json()["goals"] == ["New objective"]
    assert client.patch("/api/admin/campaigns/1", json={"goal": None}, headers=headers).status_code == 422
    assert client.patch("/api/admin/campaigns/1", json={"title": "Skills for women"}, headers=headers).status_code == 409
    client.patch("/api/admin/campaigns/1", json={"is_active": False}, headers=headers)
    assert len(client.get("/api/campaigns").json()) == 2
    r = client.patch("/api/admin/stats/4", json={"label": "People reached", "value": 26000}, headers=headers)
    assert r.json()["value"] == 26000


def test_rate_limit_and_cors():
    codes = [client.post("/api/volunteers", json=VOLUNTEER).status_code for _ in range(6)]
    assert codes[-1] == 429
    ok = client.get("/api/health", headers={"Origin": "http://localhost:5500"})
    assert ok.headers["access-control-allow-origin"] == "http://localhost:5500"
    bad = client.get("/api/health", headers={"Origin": "http://evil.example"})
    assert "access-control-allow-origin" not in bad.headers
