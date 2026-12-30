from datetime import datetime, timedelta, timezone
from types import SimpleNamespace

import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient
from jwt.exceptions import PyJWKClientConnectionError

from cloudops.config import Settings
from cloudops.main import create_app

settings = Settings(
    _env_file=None,
    environment="testing",
)

private_key = rsa.generate_private_key(
    public_exponent=65537,
    key_size=2048,
)


def create_token(**overrides):
    now = datetime.now(timezone.utc)

    claims = {
        "sub": "test-user-id",
        "iss": settings.oidc_issuer,
        "aud": settings.oidc_audience,
        "iat": now,
        "exp": now + timedelta(minutes=5),
        "typ": "Bearer",
        "email": "test@example.com",
        "preferred_username": "test-user",
    }

    claims.update(overrides)

    return jwt.encode(
        claims,
        private_key,
        algorithm="RS256",
        headers={"kid": "test-key"},
    )


@pytest.fixture
def client(monkeypatch):
    def mock_signing_key(self, kid):
        return SimpleNamespace(
            key=private_key.public_key()
        )

    monkeypatch.setattr(
        jwt.PyJWKClient,
        "get_signing_key",
        mock_signing_key,
    )

    with TestClient(create_app(settings)) as test_client:
        yield test_client


def test_missing_token(client):
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_valid_token(client):
    token = create_token()

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 200
    assert response.json()["subject"] == "test-user-id"
    assert response.json()["email"] == "test@example.com"


def test_expired_token(client):
    token = create_token(
        exp=datetime.now(timezone.utc) - timedelta(minutes=1)
    )

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


@pytest.mark.parametrize(
    "overrides",
    [
        {"aud": "another-api"},
        {"iss": "http://untrusted-server"},
        {"typ": "Refresh"},
        {"sub": ""},
    ],
)
def test_invalid_claims(client, overrides):
    token = create_token(**overrides)

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 401


def test_invalid_token(client):
    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": "Bearer invalid-token"},
    )

    assert response.status_code == 401


def test_invalid_signature(client):
    token = create_token()

    wrong_private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )

    claims = jwt.decode(
        token,
        options={"verify_signature": False},
    )

    forged_token = jwt.encode(
        claims,
        wrong_private_key,
        algorithm="RS256",
        headers={"kid": "test-key"},
    )

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {forged_token}"},
    )

    assert response.status_code == 401


def test_identity_provider_unavailable(client, monkeypatch):
    def unavailable(self, kid):
        raise PyJWKClientConnectionError(
            "Connection unavailable"
        )

    monkeypatch.setattr(
        jwt.PyJWKClient,
        "get_signing_key",
        unavailable,
    )

    token = create_token()

    response = client.get(
        "/api/v1/auth/me",
        headers={"Authorization": f"Bearer {token}"},
    )

    assert response.status_code == 503