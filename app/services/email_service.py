"""
Email service.

Application-level operations on the local inbox: listing, creating,
updating status/category, and deleting emails. Wraps `EmailRepository`
so API routes never touch SQL or dataclasses-to-schema mapping details
directly.
"""

from __future__ import annotations

from app.core.logging import get_logger
from app.domain.models import Email, EmailCategory, EmailStatus
from app.domain.schemas import EmailCreate
from app.infrastructure.repositories import EmailRepository

logger = get_logger(__name__)


class EmailService:
    """CRUD and query operations for inbox emails."""

    def __init__(self) -> None:
        self._repo = EmailRepository()

    def create_email(self, payload: EmailCreate) -> Email:
        email = Email(
            sender=payload.sender,
            recipient=payload.recipient,
            subject=payload.subject,
            body=payload.body,
        )
        self._repo.add(email)
        logger.info("Created email %s from %s", email.id, email.sender)
        return email

    def get_email(self, email_id: str) -> Email | None:
        return self._repo.get(email_id)

    def list_inbox(self, limit: int = 50) -> list[Email]:
        return self._repo.list_recent(limit=limit)

    def mark_status(self, email_id: str, status: EmailStatus) -> Email | None:
        return self._repo.update(email_id, status=status)

    def set_category(self, email_id: str, category: EmailCategory) -> Email | None:
        return self._repo.update(email_id, category=category)

    def set_summary(self, email_id: str, summary: str) -> Email | None:
        return self._repo.update(email_id, summary=summary)

    def delete_email(self, email_id: str) -> None:
        self._repo.delete(email_id)

    def seed_demo_inbox_if_empty(self) -> None:
        """Populate a handful of realistic sample emails on first run."""
        if self._repo.list_recent(limit=1):
            return
        logger.info("Seeding demo inbox with sample emails")
        samples = [
            EmailCreate(
                sender="maria.chen@northwind-consulting.com",
                recipient="me@example.com",
                subject="Q3 proposal - feedback needed by Friday",
                body=(
                    "Hi,\n\nAttached is the revised Q3 proposal. Could you review the pricing "
                    "section and send feedback by Friday EOD? We'd like to submit to the client "
                    "early next week.\n\nThanks,\nMaria"
                ),
            ),
            EmailCreate(
                sender="billing@cloudhost-services.com",
                recipient="me@example.com",
                subject="Your invoice #48213 is ready",
                body=(
                    "Your monthly invoice of $128.40 is now available in your account. "
                    "Payment will be automatically charged on the 21st. No action is required."
                ),
            ),
            EmailCreate(
                sender="james.oduya@partnerlogistics.com",
                recipient="me@example.com",
                subject="Re: Shipment delay - need updated timeline",
                body=(
                    "Hello,\n\nFollowing up on the shipment delay we discussed. Can you confirm "
                    "the new delivery window? Our warehouse team needs the updated timeline to "
                    "plan next week's schedule. Please advise ASAP.\n\nBest,\nJames"
                ),
            ),
        ]
        for sample in samples:
            self.create_email(sample)
