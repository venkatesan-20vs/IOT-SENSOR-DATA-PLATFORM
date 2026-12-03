from app.security import DEVICE_API_KEY
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():

    response = client.get("/")

    assert response.status_code == 200

    data = response.json()

    assert "message" in data


def test_health_endpoint():

    response = client.get("/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "healthy"
    assert data["database"] == "connected"


def test_get_devices():

    response = client.get("/devices")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)

def test_reading_rejects_missing_api_key():

    response = client.post(
        "/readings",
        json={
            "device_id": 1,
            "temperature": 30,
            "humidity": 65
        }
    )

    assert response.status_code == 401


def test_reading_rejects_invalid_api_key():

    response = client.post(
        "/readings",
        json={
            "device_id": 1,
            "temperature": 30,
            "humidity": 65
        },
        headers={"X-Api-Key": "wrong-key"}
    )

    assert response.status_code == 401

def test_reading_accepts_valid_api_key():

    assert DEVICE_API_KEY is not None

    response = client.post(
        "/readings",
        json={
            "device_id": 1,
            "temperature": 30,
            "humidity": 65
        },
        headers={"X-Api-Key": DEVICE_API_KEY}
    )

    assert response.status_code == 201
    assert response.json()["alert_generated"] is False

def test_high_temperature_generates_alert():

    response = client.post(
        "/readings",
        json={
            "device_id": 1,
            "temperature": 38,
            "humidity": 70
        },
        headers={"X-Api-Key": DEVICE_API_KEY}
    )

    assert response.status_code == 201

    data = response.json()

    assert data["alert_generated"] is True