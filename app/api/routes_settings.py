"""Settings routes: user preferences and application/health status."""

from __future__ import annotations

from fastapi import APIRouter

from app.agent.executor import check_openai_connectivity
from app.core.config import get_settings
from app.domain.schemas import PreferenceRead, PreferenceUpdate
from app.infrastructure.repositories import PreferenceRepository
from app.services.memory_service import MemoryService

router = APIRouter(prefix="/api/settings", tags=["settings"])


@router.get("/preferences", response_model=list[PreferenceRead])
def get_preferences() -> list[PreferenceRead]:
    repo = PreferenceRepository()
    return [PreferenceRead.model_validate(p, from_attributes=True) for p in repo.list_all()]


@router.put("/preferences", response_model=PreferenceRead)
def set_preference(payload: PreferenceUpdate) -> PreferenceRead:
    memory = MemoryService()
    pref = memory.set_preference(payload.key, payload.value)
    return PreferenceRead.model_validate(pref, from_attributes=True)


@router.get("/status")
def app_status() -> dict[str, object]:
    settings = get_settings()
    return {
        "app_env": settings.app_env,
        "model": settings.openai_model,
        "openai_configured": settings.is_configured,
        "openai_reachable": check_openai_connectivity() if settings.is_configured else False,
        "default_tone": settings.default_tone,
        "default_language": settings.default_language,
    }
