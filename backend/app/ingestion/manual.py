from datetime import datetime, timezone
from app.ingestion.base import IngestionAdapter
from app.models import IngestedMessage


class ManualAdapter(IngestionAdapter):
    """The MVP's primary entry point: a user pastes an email's sender/subject/body."""

    def __init__(self, sender: str, subject: str, body: str):
        self.sender = sender
        self.subject = subject
        self.body = body

    def fetch(self) -> list[IngestedMessage]:
        return [
            IngestedMessage(
                source="manual",
                sender=self.sender,
                subject=self.subject,
                body=self.body,
                received_at=datetime.now(timezone.utc).isoformat(),
            )
        ]
