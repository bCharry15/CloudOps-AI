from uuid import UUID

from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session

from cloudops.models import User
from cloudops.security.jwt import AuthenticatedUser


class InvalidIdentityProfileError(Exception):
    """Raised when the identity profile is incomplete."""


class ProvisionedUser(BaseModel):
    user_id: UUID
    created: bool


def provision_user(
    session: Session,
    current_user: AuthenticatedUser,
) -> ProvisionedUser:
    email = (current_user.email or "").strip()

    if (
        not email
        or len(email) > 320
        or len(current_user.issuer) > 500
        or len(current_user.subject) > 255
    ):
        raise InvalidIdentityProfileError(
            "Invalid or incomplete identity profile"
        )

    statement = (
        insert(User.__table__)
        .values(
            identity_issuer=current_user.issuer,
            identity_subject=current_user.subject,
            email=email,
            display_name=(
                current_user.username[:200]
                if current_user.username
                else None
            ),
        )
        .on_conflict_do_nothing(
            index_elements=[
                "identity_issuer",
                "identity_subject",
            ]
        )
        .returning(User.id)
    )

    user_id = session.execute(
        statement
    ).scalar_one_or_none()

    created = user_id is not None

    if user_id is None:
        statement = select(User.id).where(
            User.identity_issuer == current_user.issuer,
            User.identity_subject == current_user.subject,
        )

        user_id = session.execute(
            statement
        ).scalar_one()

    session.commit()

    return ProvisionedUser(
        user_id=user_id,
        created=created,
    )