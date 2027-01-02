from uuid import UUID

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from cloudops.api.dependencies import get_db_session
from cloudops.config import Settings
from cloudops.models import Membership
from cloudops.security.authorization import (
    OrganizationAccess,
    create_organization_access_dependency,
    require_permission,
)
from cloudops.security.permissions import Permission


class MemberSummary(BaseModel):
    user_id: UUID
    role: str


def create_organizations_router(
    settings: Settings,
) -> APIRouter:
    router = APIRouter(
        prefix="/api/v1/organizations",
        tags=["Organizations"],
    )

    get_organization_access = (
        create_organization_access_dependency(settings)
    )

    require_members_read = require_permission(
        get_organization_access,
        Permission.MEMBERS_READ,
    )

    @router.get(
        "/{organization_id}/access",
        response_model=OrganizationAccess,
    )
    def get_access(
        access: OrganizationAccess = Depends(
            get_organization_access
        ),
    ) -> OrganizationAccess:
        return access

    @router.get(
        "/{organization_id}/members",
        response_model=list[MemberSummary],
    )
    def get_members(
        access: OrganizationAccess = Depends(
            require_members_read
        ),
        session: Session = Depends(get_db_session),
        limit: int = Query(default=50, ge=1, le=100),
        offset: int = Query(default=0, ge=0),
    ) -> list[MemberSummary]:
        statement = (
            select(
                Membership.user_id,
                Membership.role_code,
            )
            .where(
                Membership.organization_id
                == access.organization_id
            )
            .order_by(Membership.user_id)
            .limit(limit)
            .offset(offset)
        )

        members = session.execute(statement).all()

        return [
            MemberSummary(
                user_id=member.user_id,
                role=member.role_code,
            )
            for member in members
        ]

    return router