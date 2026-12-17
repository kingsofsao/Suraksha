"""Wires: ingested message -> classifier (ML+rules) -> risk score -> notification
decision -> SQLite row. One shared instance is created at app startup and
reused for every request and every simulated tick."""
import json
import sqlite3

from app.ml.classifier import Classifier
from app.engine.risk import score_risk, recommended_action
from app.engine.notifications import decide_notification
from app.models import IngestedMessage


class EmptyMessageError(ValueError):
    pass


class ProcessingPipeline:
    def __init__(self, conn: sqlite3.Connection, classifier: Classifier):
        self.conn = conn
        self.classifier = classifier

    def process(self, message: IngestedMessage) -> int:
        if not message.body.strip():
            raise EmptyMessageError("Email body cannot be empty")

        result = self.classifier.classify(f"{message.subject}\n{message.body}", sender=message.sender)
        risk_score, risk_level = score_risk(result)
        action = recommended_action(result.label, risk_level)
        notification = decide_notification(result.label, risk_level, result.urgency)

        cursor = self.conn.execute(
            """
            INSERT INTO emails (
                source, sender, subject, body, received_at,
                label, label_confidence, risk_score, risk_level,
                urgency, urgency_confidence, reasons, indicators,
                recommended_action, notification_action, notification_reason,
                user_feedback, created_at
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,NULL, datetime('now'))
            """,
            (
                message.source, message.sender, message.subject, message.body, message.received_at,
                result.label, result.label_confidence, risk_score, risk_level,
                result.urgency, result.urgency_confidence,
                json.dumps(result.reasons), json.dumps(result.indicators),
                action, notification.action, notification.reason,
            ),
        )
        self.conn.commit()
        return cursor.lastrowid
