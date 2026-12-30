from unittest.mock import Mock

from fastapi.testclient import TestClient

from cloudops.config import Settings
from cloudops.database import Database
from cloudops.main import create_app

settings = Settings(
    _env_file=None,
    app_name="CloudOps AI",
    app_version="0.1.0",
    environment="testing",
)


def test_root():
    with TestClient(create_app(settings)) as client:
        response = client.get("/")

    assert response.status_code == 200
    assert response.json()["name"] == "CloudOps AI"
    assert response.json()["status"] == "running"


def test_liveness():
    with TestClient(create_app(settings)) as client:
        response = client.get("/health/live")

    assert response.status_code == 200
    assert response.json() == {
        "status": "alive",
        "service": "cloudops-ai-backend",
    }


def test_readiness_database_available():
    database = Mock(spec=Database)
    database.ping.return_value = True

    with TestClient(create_app(settings, database)) as client:
        response = client.get("/health/ready")

    assert response.status_code == 200
    assert response.json() == {
        "status": "ready",
        "service": "cloudops-ai-backend",
        "database": "up",
    }


def test_readiness_database_unavailable():
    database = Mock(spec=Database)
    database.ping.return_value = False

    with TestClient(create_app(settings, database)) as client:
        response = client.get("/health/ready")

    assert response.status_code == 503
    assert response.json() == {
        "status": "not_ready",
        "service": "cloudops-ai-backend",
        "database": "down",
    }
