from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.pool import StaticPool

from cloudops.config import Settings
from cloudops.database import Database
from cloudops.main import create_app
from cloudops.models import (
    Base,
    Membership,
    Organization,
    Role,
    User,
)
from cloudops.security.jwt import (
    AuthenticatedUser,
    TokenValidator,
)
from cloudops.security.permissions import (
    Permission,
    get_permissions,
)

settings = Settings(
    _env_file=None,
    environment="testing",
    db_password=None,
)

ORG_A = uuid4()
ORG_B = uuid4()
ORG_C = uuid4()

USER_ID = uuid4()
OTHER_USER_ID = uuid4()

AUTH_HEADERS = {
    "Authorization": "Bearer test-token"
}


@pytest.fixture
def client(monkeypatch):
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )

    Base.metadata.create_all(engine)

    with engine.begin() as connection:
        connection.execute(
            Organization.__table__.insert(),
            [
                {
                    "id": ORG_A,
                    "name": "Company A",
                    "slug": "company-a",
                },
                {
                    "id": ORG_B,
                    "name": "Company B",
                    "slug": "company-b",
                },
                {
                    "id": ORG_C,
                    "name": "Company C",
                    "slug": "company-c",
                },
            ],
        )

        connection.execute(
            User.__table__.insert(),
            [
                {
                    "id": USER_ID,
                    "identity_issuer": settings.oidc_issuer,
                    "identity_subject": "test-user",
                    "email": "test@example.com",
                },
                {
                    "id": OTHER_USER_ID,
                    "identity_issuer": settings.oidc_issuer,
                    "identity_subject": "other-user",
                    "email": "other@example.com",
                },
            ],
        )

        connection.execute(
            Role.__table__.insert(),
            [
                {
                    "code": "organization_admin",
                    "name": "Organization Admin",
                },
                {
                    "code": "viewer",
                    "name": "Viewer",
                },
            ],
        )

        connection.execute(
            Membership.__table__.insert(),
            [
                {
                    "organization_id": ORG_A,
                    "user_id": USER_ID,
                    "role_code": "organization_admin",
                },
                {
                    "organization_id": ORG_B,
                    "user_id": USER_ID,
                    "role_code": "viewer",
                },
                {
                    "organization_id": ORG_B,
                    "user_id": OTHER_USER_ID,
                    "role_code": "viewer",
                },
            ],
        )

    def mock_validate(self, token):
        return AuthenticatedUser(
            subject="test-user",
            issuer=settings.oidc_issuer,
            email="test@example.com",
        )

    monkeypatch.setattr(
        TokenValidator,
        "validate",
        mock_validate,
    )

    database = Database(settings)
    database.engine = engine

    with TestClient(
        create_app(settings, database)
    ) as test_client:
        yield test_client


def test_admin_permissions(client):
    response = client.get(
        f"/api/v1/organizations/{ORG_A}/access",
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 200
    assert response.json()["role"] == "organization_admin"
    assert "members:read" in response.json()["permissions"]


def test_viewer_permissions(client):
    response = client.get(
        f"/api/v1/organizations/{ORG_B}/access",
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 200
    assert response.json()["role"] == "viewer"
    assert response.json()["permissions"] == [
        "incidents:read"
    ]


def test_cross_organization_access_denied(client):
    response = client.get(
        f"/api/v1/organizations/{ORG_C}/access",
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 403


def test_admin_can_read_members(client):
    response = client.get(
        f"/api/v1/organizations/{ORG_A}/members",
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 200
    assert response.json() == [
        {
            "user_id": str(USER_ID),
            "role": "organization_admin",
        }
    ]


def test_viewer_cannot_read_members(client):
    response = client.get(
        f"/api/v1/organizations/{ORG_B}/members",
        headers=AUTH_HEADERS,
    )

    assert response.status_code == 403


def test_unauthenticated_access(client):
    response = client.get(
        f"/api/v1/organizations/{ORG_A}/access"
    )

    assert response.status_code == 401


def test_unknown_role_has_no_permissions():
    assert get_permissions("unknown_role") == frozenset()


def test_devops_permissions():
    permissions = get_permissions("devops_engineer")

    assert Permission.INCIDENTS_READ in permissions
    assert Permission.INCIDENTS_WRITE in permissions
    assert Permission.MEMBERS_MANAGE not in permissions