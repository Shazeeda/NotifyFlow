from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_valid_notification():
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


def test_unsupported_event():
    response = client.post(
        "/notifications",
        json={
            "customer_id": "C1001",
            "email": "customer@example.com",
            "event_type": "invalid_event"
        }
    )

    assert response.status_code == 400


def test_invalid_email():
    response = client.post(
        "/notifications",
        json={
            "customer_id": "C1001",
            "email": "invalid-email",
            "event_type": "policy_renewal"
        }
    )

    assert response.status_code == 422