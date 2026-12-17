import random
from datetime import datetime, timezone
from app.ingestion.base import IngestionAdapter
from app.models import IngestedMessage

_TEMPLATES = [
    ("alerts@{d}.com", "Security alert: confirm your password", "Your account will be suspended unless you verify your account now. Click http://192.168.1.{n}/login and confirm your password immediately."),
    ("promo@{d}.com", "Huge discount on {t} today only!!!", "Buy now and save big on {t}, limited time offer, unsubscribe anytime, act now before it's gone."),
    ("hr@{d}.com", "Internship offer update", "We are pleased to update you on your internship application for {t}, please respond by Friday."),
    ("billing@{d}.com", "Please review this invoice", "Please review the attached invoice for {t} and reply with your account information to confirm payment."),
    ("team@{d}.com", "Weekly update: {t}", "Here is the latest update on {t}. Things are progressing well and on schedule."),
    ("exams@{d}.com", "Exam schedule released", "The exam schedule for {t} has been released, please check the portal and prepare by Friday."),
]
_DOMAINS = ["example", "acmecorp", "universityportal", "shopnow", "mailservice"]
_TOPICS = ["the budget", "the hackathon", "the semester exam", "the product launch", "client onboarding"]


class SimulatedAdapter(IngestionAdapter):
    """Generates one synthetic incoming email per call, for the live simulation feature."""

    def __init__(self, seed: int | None = None):
        self._rng = random.Random(seed)

    def fetch(self) -> list[IngestedMessage]:
        sender_t, subj_t, body_t = self._rng.choice(_TEMPLATES)
        domain = self._rng.choice(_DOMAINS)
        topic = self._rng.choice(_TOPICS)
        n = self._rng.randint(1, 250)
        msg = IngestedMessage(
            source="simulated",
            sender=sender_t.format(d=domain),
            subject=subj_t.format(t=topic),
            body=body_t.format(t=topic, n=n),
            received_at=datetime.now(timezone.utc).isoformat(),
        )
        return [msg]
