from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2AuthorizationCodeBearer

from cloudops.config import Settings
from cloudops.security.jwt import (
    AuthenticatedUser,
    AuthenticationError,
    IdentityProviderUnavailableError,
    TokenValidator,
)


def create_current_user_dependency(settings: Settings):
    oauth2_scheme = OAuth2AuthorizationCodeBearer(
        authorizationUrl=settings.oidc_authorization_url,
        tokenUrl=settings.oidc_token_url,
        scopes={
            "openid": "Authenticate the user",
            "profile": "Access the user profile",
            "email": "Access the user email",
        },
    )

    validator = TokenValidator(settings)

    def get_current_user(
        token: str = Depends(oauth2_scheme),
    ) -> AuthenticatedUser:
        try:
            return validator.validate(token)

        except AuthenticationError as exc:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid or expired access token",
                headers={"WWW-Authenticate": "Bearer"},
            ) from exc

        except IdentityProviderUnavailableError as exc:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="Identity provider unavailable",
            ) from exc

    return get_current_user