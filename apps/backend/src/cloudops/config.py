from typing import Literal

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "CloudOps AI"
    app_version: str = "0.1.0"

    environment: Literal[
        "development",
        "testing",
        "staging",
        "production",
    ] = "development"

    # Database settings
    db_host: str = "localhost"
    db_port: int = 5432
    db_name: str = "cloudops"
    db_user: str = "cloudops_app"
    db_password: SecretStr | None = None

    # Authentication settings
    oidc_issuer: str = "http://localhost:8080/realms/cloudops"
    oidc_jwks_url: str = (
        "http://localhost:8080/realms/cloudops"
        "/protocol/openid-connect/certs"
    )
    oidc_audience: str = "cloudops-api"
    oidc_swagger_client_id: str = "cloudops-swagger"

    model_config = SettingsConfigDict(
        env_prefix="CLOUDOPS_",
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def is_production(self) -> bool:
        return self.environment == "production"

    @property
    def docs_enabled(self) -> bool:
        return not self.is_production

    @property
    def oidc_authorization_url(self) -> str:
        return (
            f"{self.oidc_issuer}/protocol/openid-connect/auth"
        )

    @property
    def oidc_token_url(self) -> str:
        return (
            f"{self.oidc_issuer}/protocol/openid-connect/token"
        )