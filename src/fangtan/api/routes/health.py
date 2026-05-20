"""Liveness / metadata endpoints."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from fangtan import __version__
from fangtan.api.deps import settings_dep
from fangtan.api.schemas import HealthResponse
from fangtan.settings import Settings

router = APIRouter(tags=["meta"])


@router.get("/health", response_model=HealthResponse)
async def health(settings: Settings = Depends(settings_dep)) -> HealthResponse:
    return HealthResponse(
        version=__version__,
        llm_enabled=settings.llm_enabled,
        cache_backend=settings.cache_backend,
    )


@router.get("/version")
async def version() -> dict[str, str]:
    return {"version": __version__}
