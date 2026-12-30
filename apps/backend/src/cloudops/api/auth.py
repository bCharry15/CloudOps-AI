from fastapi import APIRouter, Depends

from cloudops.config import Settings
from cloudops.security.dependencies import (
    create_current_user_dependency,
)
from cloudops.security.jwt import AuthenticatedUser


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

    return router