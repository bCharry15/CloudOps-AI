from contextlib import asynccontextmanager

from fastapi import FastAPI

from cloudops.api.auth import create_auth_router
from cloudops.api.health import router as health_router
from cloudops.api.organizations import create_organizations_router
from cloudops.config import Settings
from cloudops.database import Database


def create_app(
    settings: Settings | None = None,
    database: Database | None = None,
) -> FastAPI:
    settings = settings or Settings()

    if database is None:
        database = Database(settings)

    @asynccontextmanager
    async def lifespan(_: FastAPI):
        try:
            yield
        finally:
            database.dispose()

    application = FastAPI(
        title=f"{settings.app_name} API",
        description=(
            "Intelligent cloud operations and "
            "incident management platform."
        ),
        version=settings.app_version,
        docs_url="/docs" if settings.docs_enabled else None,
        redoc_url="/redoc" if settings.docs_enabled else None,
        openapi_url=(
            "/openapi.json" if settings.docs_enabled else None
        ),
        swagger_ui_init_oauth={
            "clientId": settings.oidc_swagger_client_id,
            "appName": settings.app_name,
            "usePkceWithAuthorizationCodeGrant": True,
            "scopes": "openid profile email",
        },
        lifespan=lifespan,
    )

    application.state.database = database

    application.include_router(health_router)
    application.include_router(create_auth_router(settings))
    application.include_router(create_organizations_router(settings))
    @application.get("/", tags=["General"])
    def root() -> dict[str, str]:
        return {
            "name": settings.app_name,
            "version": settings.app_version,
            "status": "running",
        }

    return application


app = create_app()