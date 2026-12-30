from uuid import UUID

from fastapi import Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from cloudops.api.dependencies import get_db_session
from cloudops.config import Settings
from cloudops.models import Membership, User
from cloudops.security.dependencies import (
    create_current_user_dependency,
)
from cloudops.security.jwt import AuthenticatedUser
from cloudops.security.permissions import (
    Permission,
    get_permissions,
)


class OrganizationAccess(BaseModel):
    organization_id: UUID
    role: str
    permissions: list[Permission]


def create_organization_access_dependency(
    settings: Settings,
):
    get_current_user = create_current_user_dependency(settings)

    def get_organization_access(
        organization_id: UUID,
        current_user: AuthenticatedUser = Depends(get_current_user),
        session: Session = Depends(get_db_session),
    ) -> OrganizationAccess:
        statement = (
            select(Membership.role_code)
            .join(
                User,
                User.id == Membership.user_id,
            )
            .where(
                Membership.organization_id == organization_id,
                User.identity_issuer == current_user.issuer,
                User.identity_subject == current_user.subject,
            )
        )

        role_code = session.execute(
            statement
        ).scalar_one_or_none()

        if role_code is None:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Organization access denied",
            )

        permissions = get_permissions(role_code)

        if not permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Organization access denied",
            )

        return OrganizationAccess(
            organization_id=organization_id,
            role=role_code,
            permissions=sorted(permissions),
        )

    return get_organization_access


def require_permission(
    get_organization_access,
    permission: Permission,
):
    def check_permission(
        access: OrganizationAccess = Depends(
            get_organization_access
        ),
    ) -> OrganizationAccess:
        if permission not in access.permissions:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )

        return access

    return check_permission