from contextlib import asynccontextmanager

from fastapi import FastAPI

from cloudops.api.health import router as health_router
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
        description=("Intelligent cloud operations and incident management platform."),
        version=settings.app_version,
        docs_url="/docs" if settings.docs_enabled else None,
        redoc_url="/redoc" if settings.docs_enabled else None,
        openapi_url=("/openapi.json" if settings.docs_enabled else None),
        lifespan=lifespan,
    )

    application.state.database = database

    application.include_router(health_router)

    @application.get("/", tags=["General"])
    def root() -> dict[str, str]:
        return {
            "name": settings.app_name,
            "version": settings.app_version,
            "status": "running",
        }

    return application


app = create_app()
