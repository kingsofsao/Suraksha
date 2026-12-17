"""Notification decision engine -- the centerpiece: every email gets exactly
one recorded action with a plain-English reason, decided by an explicit,
inspectable rule table (not a black box)."""
from dataclasses import dataclass


@dataclass
class NotificationDecision:
    action: str  # security_alert | warning | priority | normal | spam_folder
    reason: str


def decide_notification(label: str, risk_level: str, urgency: str) -> NotificationDecision:
    if label == "Phishing" or risk_level == "Critical":
        return NotificationDecision(
            action="security_alert",
            reason=f"Label='{label}' with risk level '{risk_level}' always triggers an immediate security alert",
        )
    if label == "Suspicious" or risk_level == "High":
        return NotificationDecision(
            action="warning",
            reason=f"Label='{label}' with risk level '{risk_level}' triggers a warning notification",
        )
    if label == "Spam":
        return NotificationDecision(
            action="spam_folder",
            reason="Label='Spam' is routed to the spam category, no notification shown",
        )
    if label == "Safe" and urgency in ("Critical", "Urgent"):
        return NotificationDecision(
            action="priority",
            reason=f"Label='Safe' but urgency='{urgency}' triggers a priority notification for an important legitimate email",
        )
    return NotificationDecision(
        action="normal",
        reason="Label='Safe' with normal urgency goes to the normal inbox with no special notification",
    )
