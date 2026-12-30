from fastapi.testclient import TestClient

from cloudops.main import create_app

client = TestClient(create_app())


def test_root():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["name"] == "CloudOps AI"
    assert response.json()["status"] == "running"


def test_liveness():
    response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {
        "status": "alive",
        "service": "cloudops-ai-backend",
    }


def test_readiness():
    response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "service": "cloudops-ai-backend",
    }
