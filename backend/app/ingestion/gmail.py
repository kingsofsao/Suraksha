"""Future seam: real Gmail integration via OAuth 2.0 + Gmail API.
Not implemented in the MVP (Priority 2 per the product plan); kept here so the
adapter interface is already fixed and the processing pipeline never has to
change when this is built."""
from app.ingestion.base import IngestionAdapter
from app.models import IngestedMessage


class GmailAdapter(IngestionAdapter):
    def __init__(self, oauth_token: str | None = None):
        self.oauth_token = oauth_token

    def fetch(self) -> list[IngestedMessage]:
        raise NotImplementedError(
            "Gmail integration is not implemented in this MVP. "
            "Configure OAuth 2.0 credentials via environment variables and "
            "implement fetch() using the Gmail API when ready."
        )
