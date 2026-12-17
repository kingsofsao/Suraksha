import json
import os
from datetime import datetime, timezone
from app.ingestion.base import IngestionAdapter
from app.models import IngestedMessage

_SAMPLE_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "sample_messages.json")


class SampleAdapter(IngestionAdapter):
    """Loads the bundled predefined sample emails (safe/spam/phishing/suspicious mix)."""

    def fetch(self) -> list[IngestedMessage]:
        with open(_SAMPLE_PATH, encoding="utf-8") as f:
            raw = json.load(f)
        return [
            IngestedMessage(
                source="sample",
                sender=item["sender"],
                subject=item["subject"],
                body=item["body"],
                received_at=item.get("received_at", datetime.now(timezone.utc).isoformat()),
            )
            for item in raw
        ]
