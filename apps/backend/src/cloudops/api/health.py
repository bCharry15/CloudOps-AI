from fastapi import APIRouter, Request, Response, status
from pydantic import BaseModel

router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


class HealthResponse(BaseModel):
    status: str
    service: str


class ReadinessResponse(HealthResponse):
    database: str


@router.get("/live", response_model=HealthResponse)
def liveness() -> HealthResponse:
    return HealthResponse(
        status="alive",
        service="cloudops-ai-backend",
    )


@router.get("/ready", response_model=ReadinessResponse)
def readiness(
    request: Request,
    response: Response,
) -> ReadinessResponse:
    database_ready = request.app.state.database.ping()

    if not database_ready:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE

    return ReadinessResponse(
        status="ready" if database_ready else "not_ready",
        service="cloudops-ai-backend",
        database="up" if database_ready else "down",
    )
