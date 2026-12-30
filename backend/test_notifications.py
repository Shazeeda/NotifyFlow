import os
import pytest
from unittest.mock import Mock
from types import SimpleNamespace

os.environ["DATABASE_URL"] = "sqlite://"

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session
from sqlalchemy.pool import StaticPool
from kombu.exceptions import OperationalError
from database import Base, get_db
from main import app
import tasks


@pytest.fixture
def test_engine():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool
    )

    Base.metadata.create_all(bind=engine)

    yield engine

    engine.dispose()


@pytest.fixture
def mock_queue(monkeypatch):
    mock = Mock(
        return_value=SimpleNamespace(id="test-task-id")
    )

    monkeypatch.setattr(
        tasks.process_notification,
        "delay",
        mock
    )

    return mock


@pytest.fixture
def client(test_engine, mock_queue):

    def override_get_db():
        with Session(test_engine) as db:
            yield db

    app.dependency_overrides[get_db] = override_get_db

    try:
        with TestClient(app) as test_client:
            yield test_client
    finally:
        app.dependency_overrides.clear()


def test_valid_notification(client, mock_queue):
    response = client.post(
        "/notifications",
        json={
            "customer_id": "C1001",
            "email": "customer@example.com",
            "event_type": "payment_received"
        }
    )

    assert response.status_code == 202
    assert response.json()["status"] == "queued"
    assert response.json()["task_id"] == "test-task-id"

    mock_queue.assert_called_once_with(
        response.json()["notification_id"]
    )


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

    assert created.status_code == 202

    response = client.get("/notifications")

    assert response.status_code == 200
    assert len(response.json()) == 1


def test_queue_failure(client, mock_queue):
    mock_queue.side_effect = OperationalError(
        "Redis unavailable"
    )

    response = client.post(
        "/notifications",
        json={
            "customer_id": "C1001",
            "email": "customer@example.com",
            "event_type": "payment_received"
        }
    )

    assert response.status_code == 503

    records = client.get("/notifications").json()

    assert records[0]["status"] == "queue_failed"


def test_worker_processing(client, test_engine, monkeypatch):
    created = client.post(
        "/notifications",
        json={
            "customer_id": "C1001",
            "email": "customer@example.com",
            "event_type": "policy_renewal"
        }
    )

    assert created.status_code == 202

    notification_id = created.json()["notification_id"]

    monkeypatch.setattr(
        tasks,
        "SessionLocal",
        lambda: Session(test_engine)
    )

    tasks.process_notification.run(notification_id)

    records = client.get("/notifications").json()

    assert records[0]["status"] == "processed"