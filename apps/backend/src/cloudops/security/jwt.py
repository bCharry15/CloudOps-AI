import jwt
from jwt import PyJWKClient
from jwt.exceptions import (
    InvalidTokenError,
    PyJWKClientConnectionError,
    PyJWTError,
)
from pydantic import BaseModel

from cloudops.config import Settings


class AuthenticationError(Exception):
    """Raised when an access token cannot be validated."""


class IdentityProviderUnavailableError(Exception):
    """Raised when the identity provider cannot be reached."""


class AuthenticatedUser(BaseModel):
    subject: str
    issuer: str
    email: str | None = None
    username: str | None = None


class TokenValidator:
    def __init__(self, settings: Settings):
        self.issuer = settings.oidc_issuer
        self.audience = settings.oidc_audience

        self.jwks_client = PyJWKClient(
            settings.oidc_jwks_url,
            cache_keys=False,
            cache_jwk_set=True,
            lifespan=300,
            timeout=5,
        )

    def validate(self, token: str) -> AuthenticatedUser:
        try:
            header = jwt.get_unverified_header(token)

            if header.get("alg") != "RS256":
                raise InvalidTokenError(
                    "Unsupported signing algorithm"
                )

            kid = header.get("kid")

            if not isinstance(kid, str) or not kid:
                raise InvalidTokenError("Missing signing key ID")

            signing_key = self.jwks_client.get_signing_key(kid)

            claims = jwt.decode(
                token,
                signing_key.key,
                algorithms=["RS256"],
                audience=self.audience,
                issuer=self.issuer,
                options={
                    "require": [
                        "exp",
                        "iat",
                        "iss",
                        "aud",
                        "sub",
                        "typ",
                    ]
                },
            )

            if claims["typ"] != "Bearer":
                raise InvalidTokenError("Invalid token type")

            if not claims["sub"].strip():
                raise InvalidTokenError("Invalid subject")

            return AuthenticatedUser(
                subject=claims["sub"],
                issuer=claims["iss"],
                email=claims.get("email"),
                username=claims.get("preferred_username"),
            )

        except PyJWKClientConnectionError as exc:
            raise IdentityProviderUnavailableError(
                "Identity provider unavailable"
            ) from exc

        except (
            PyJWTError,
            ValueError,
            TypeError,
            OverflowError,
        ) as exc:
            raise AuthenticationError(
                "Invalid access token"
            ) from exc