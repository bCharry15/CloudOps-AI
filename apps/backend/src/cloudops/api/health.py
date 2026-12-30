from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(
    prefix="/health",
    tags=["Health"],
)


class HealthResponse(BaseModel):
    status: str
    service: str


@router.get("/live", response_model=HealthResponse)
def liveness() -> HealthResponse:
    return HealthResponse(
        status="alive",
        service="cloudops-ai-backend",
    )


@router.get("/ready", response_model=HealthResponse)
def readiness() -> HealthResponse:
    return HealthResponse(
        status="ready",
        service="cloudops-ai-backend",
    )
