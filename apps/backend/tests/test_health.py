from fastapi.testclient import TestClient

from cloudops.config import Settings
from cloudops.main import create_app

settings = Settings(
    _env_file=None,
    app_name="CloudOps AI",
    app_version="0.1.0",
    environment="testing",
)

client = TestClient(create_app(settings))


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
