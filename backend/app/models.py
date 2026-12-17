"""Shared types. IngestedMessage is the common shape every ingestion adapter
(manual, sample, future Gmail/Outlook) must produce, so the classification
pipeline never needs to know where a message came from."""
from dataclasses import dataclass, field
from typing import Optional
from pydantic import BaseModel, Field


@dataclass
class IngestedMessage:
    source: str
    sender: str
    subject: str
    body: str
    received_at: str


class ManualEmailIn(BaseModel):
    sender: str = Field(min_length=1, max_length=320)
    subject: str = Field(default="", max_length=500)
    body: str = Field(min_length=1, max_length=20_000)


class EmailRecord(BaseModel):
    id: int
    source: str
    sender: str
    subject: str
    body: str
    received_at: str
    label: str
    label_confidence: float
    risk_score: int
    risk_level: str
    urgency: str
    urgency_confidence: float
    reasons: list[str]
    indicators: list[str]
    recommended_action: str
    notification_action: str
    notification_reason: str
    user_feedback: Optional[str] = None
    created_at: str


class FeedbackIn(BaseModel):
    correct_label: Optional[str] = None
    note: Optional[str] = None
