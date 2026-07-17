"""Inbox routes: list, create, update, and delete emails."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException, status

from app.core.logging import get_logger
from app.domain.schemas import EmailCreate, EmailRead, EmailUpdate
from app.services.email_service import EmailService

router = APIRouter(prefix="/api/inbox", tags=["inbox"])
logger = get_logger(__name__)


@router.get("", response_model=list[EmailRead])
def list_inbox(limit: int = 50) -> list[EmailRead]:
    service = EmailService()
    emails = service.list_inbox(limit=limit)
    return [EmailRead.model_validate(e, from_attributes=True) for e in emails]


@router.post("", response_model=EmailRead, status_code=status.HTTP_201_CREATED)
def create_email(payload: EmailCreate) -> EmailRead:
    service = EmailService()
    email = service.create_email(payload)
    return EmailRead.model_validate(email, from_attributes=True)


@router.get("/{email_id}", response_model=EmailRead)
def get_email(email_id: str) -> EmailRead:
    service = EmailService()
    email = service.get_email(email_id)
    if email is None:
        raise HTTPException(status_code=404, detail="Email not found")
    return EmailRead.model_validate(email, from_attributes=True)


@router.patch("/{email_id}", response_model=EmailRead)
def update_email(email_id: str, payload: EmailUpdate) -> EmailRead:
    service = EmailService()
    email = service.get_email(email_id)
    if email is None:
        raise HTTPException(status_code=404, detail="Email not found")

    if payload.status is not None:
        email = service.mark_status(email_id, payload.status)
    if payload.category is not None:
        email = service.set_category(email_id, payload.category)
    if payload.summary is not None:
        email = service.set_summary(email_id, payload.summary)

    return EmailRead.model_validate(email, from_attributes=True)


@router.delete("/{email_id}", status_code=status.HTTP_204_NO_CONTENT, response_model=None)
def delete_email(email_id: str) -> None:
    service = EmailService()
    service.delete_email(email_id)
