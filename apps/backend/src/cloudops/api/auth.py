from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from cloudops.api.dependencies import get_db_session
from cloudops.config import Settings
from cloudops.security.dependencies import (
    create_current_user_dependency,
)
from cloudops.security.jwt import AuthenticatedUser
from cloudops.services.users import (
    InvalidIdentityProfileError,
    ProvisionedUser,
    provision_user,
)


def create_auth_router(settings: Settings) -> APIRouter:
    router = APIRouter(
        prefix="/api/v1/auth",
        tags=["Authentication"],
    )

    get_current_user = create_current_user_dependency(settings)

    @router.get("/me", response_model=AuthenticatedUser)
    def get_me(
        current_user: AuthenticatedUser = Depends(get_current_user),
    ) -> AuthenticatedUser:
        return current_user

    @router.post(
        "/provision",
        response_model=ProvisionedUser,
    )
    def provision(
        current_user: AuthenticatedUser = Depends(get_current_user),
        session: Session = Depends(get_db_session),
    ) -> ProvisionedUser:
        try:
            return provision_user(
                session,
                current_user,
            )

        except InvalidIdentityProfileError as exc:
            raise HTTPException(
                status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
                detail="Invalid or incomplete identity profile",
            ) from exc

    return router