import os
import pytest

os.environ["DATABASE_URL"] = "sqlite://"

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from database import Base, get_db
from main import app


@pytest.fixture
def client():
    test_engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=test_engine)

    def override_get_db():
        with Session(test_engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()
        test_engine.dispose()


def test_valid_notification(client):
    response = client.post(
        "/notifications",
        json={
            "customer_id": "C1001",
            "email": "customer@example.com",
            "event_type": "payment_received"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Thank you for your payment."
    assert "notification_id" in response.json()


def test_unsupported_event(client):
    response = client.post(
        "/notifications",
        json={
            "customer_id": "C1001",
            "email": "customer@example.com",
            "event_type": "invalid_event"
        }
    )

    assert response.status_code == 400


def test_invalid_email(client):
    response = client.post(
        "/notifications",
        json={
            "customer_id": "C1001",
            "email": "invalid-email",
            "event_type": "policy_renewal"
        }
    )

    assert response.status_code == 422


def test_get_notifications(client):
    created = client.post(
        "/notifications",
        json={
            "customer_id": "C1001",
            "email": "customer@example.com",
            "event_type": "policy_renewal"
        }
    )

    assert created.status_code == 200

    response = client.get("/notifications")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["id"] == created.json()["notification_id"]
    assert response.json()[0]["event_type"] == "policy_renewal"