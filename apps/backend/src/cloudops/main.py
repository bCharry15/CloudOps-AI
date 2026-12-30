from fastapi import FastAPI

from cloudops.api.health import router as health_router


def create_app() -> FastAPI:
    application = FastAPI(
        title="CloudOps AI API",
        description=("Intelligent cloud operations and incident management platform."),
        version="0.1.0",
    )

    application.include_router(health_router)

    @application.get("/", tags=["General"])
    def root() -> dict[str, str]:
        return {
            "name": "CloudOps AI",
            "version": "0.1.0",
            "status": "running",
        }

    return application


app = create_app()
