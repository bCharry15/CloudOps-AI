import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from cloudops.config import Settings
from cloudops.main import create_app


def test_environment_variables(monkeypatch):
    monkeypatch.setenv(
        "CLOUDOPS_APP_NAME",
        "CloudOps Test",
    )

    settings = Settings(
        _env_file=None,
        environment="testing",
    )

    assert settings.app_name == "CloudOps Test"


def test_invalid_environment():
    with pytest.raises(ValidationError):
        Settings(
            _env_file=None,
            environment="invalid",
        )


def test_app_configuration():
    settings = Settings(
        _env_file=None,
        app_name="CloudOps Test",
        app_version="0.2.0",
        environment="testing",
    )

    application = create_app(settings)
    client = TestClient(application)

    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["name"] == "CloudOps Test"
    assert response.json()["version"] == "0.2.0"


def test_production_docs_disabled():
    settings = Settings(
        _env_file=None,
        environment="production",
    )

    client = TestClient(create_app(settings))

    assert client.get("/docs").status_code == 404
    assert client.get("/redoc").status_code == 404
    assert client.get("/openapi.json").status_code == 404
