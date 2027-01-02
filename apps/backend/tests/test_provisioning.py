from unittest.mock import Mock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from cloudops.api.dependencies import get_db_session
from cloudops.config import Settings
from cloudops.main import create_app
from cloudops.security.jwt import (
    AuthenticatedUser,
    TokenValidator,
)

settings = Settings(
    _env_file=None,
    environment="testing",
)

USER_ID = uuid4()

AUTH_HEADERS = {
    "Authorization": "Bearer test-token"
}


@pytest.fixture
def client(monkeypatch):
    session = Mock(spec=Session)

    def mock_validate(self, token):
        return AuthenticatedUser(
            subject="test-user",
            issuer=settings.oidc_issuer,
            email="user@example.com",
            username="test-user",
        )

    monkeypatch.setattr(
        TokenValidator,
        "validate",
        mock_validate,
    )

    app = create_app(settings)

    app.dependency_overrides[get_db_session] = (
        lambda: session
    )

    with TestClient(app) as test_client:
        yield test_client, session


def test_provision_new_user(client):
    test_client, session = client

    session.execute.return_value.scalar_one_or_none.return_value = (
        USER_ID
    )

    response = test_client.post(
        "/api/v1/auth/provision",
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 200
    assert response.json() == {
        "user_id": str(USER_ID),
        "created": True,
    }

    session.commit.assert_called_once()


def test_provision_existing_user(client):
    test_client, session = client

    session.execute.return_value.scalar_one_or_none.return_value = None
    session.execute.return_value.scalar_one.return_value = USER_ID

    response = test_client.post(
        "/api/v1/auth/provision",
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 200
    assert response.json() == {
        "user_id": str(USER_ID),
        "created": False,
    }

    assert session.execute.call_count == 2
    session.commit.assert_called_once()


def test_provision_unauthenticated_user(client):
    test_client, session = client

    response = test_client.post(
        "/api/v1/auth/provision"
    )

    assert response.status_code == 401
    session.commit.assert_not_called()


def test_provision_without_email(client, monkeypatch):
    test_client, session = client

    def mock_validate(self, token):
        return AuthenticatedUser(
            subject="test-user",
            issuer=settings.oidc_issuer,
        )

    monkeypatch.setattr(
        TokenValidator,
        "validate",
        mock_validate,
    )

    response = test_client.post(
        "/api/v1/auth/provision",
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 422
    session.execute.assert_not_called()
    session.commit.assert_not_called()