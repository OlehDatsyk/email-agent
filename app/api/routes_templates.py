"""Prompt template routes."""

from __future__ import annotations

from fastapi import APIRouter, status

from app.domain.schemas import PromptTemplateCreate, PromptTemplateRead
from app.services.template_service import TemplateService

router = APIRouter(prefix="/api/templates", tags=["templates"])


@router.get("", response_model=list[PromptTemplateRead])
def list_templates() -> list[PromptTemplateRead]:
    service = TemplateService()
    templates = service.list_templates()
    return [PromptTemplateRead.model_validate(t, from_attributes=True) for t in templates]


@router.post("", response_model=PromptTemplateRead, status_code=status.HTTP_201_CREATED)
def create_template(payload: PromptTemplateCreate) -> PromptTemplateRead:
    service = TemplateService()
    template = service.create_template(payload)
    return PromptTemplateRead.model_validate(template, from_attributes=True)


@router.delete("/{template_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
def delete_template(template_id: str) -> None:
    service = TemplateService()
    service.delete_template(template_id)
