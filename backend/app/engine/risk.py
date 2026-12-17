"""Risk scoring engine. Thresholds are explicit and configurable (not
calibrated probabilities) per spec: 0-24 Low, 25-49 Moderate, 50-74 High,
75-100 Critical."""
from app.ml.classifier import ClassificationResult

THRESHOLDS = [(25, "Low"), (50, "Moderate"), (75, "High"), (101, "Critical")]

_BASE_SCORE = {"Safe": 5, "Suspicious": 55, "Spam": 20, "Phishing": 85}


def risk_level_for(score: int) -> str:
    for ceiling, level in THRESHOLDS:
        if score < ceiling:
            return level
    return "Critical"


def _clamp(value: int) -> int:
    return max(0, min(100, value))


def score_risk(result: ClassificationResult) -> tuple[int, str]:
    base = _BASE_SCORE.get(result.label, 30)
    indicator_bonus = min(len(result.indicators) * 3, 15) if result.label != "Safe" else 0
    # a phishing email imitating urgency is more dangerous, not less
    urgency_bonus = 5 if result.label in ("Suspicious", "Phishing") and result.urgency in ("Urgent", "Critical") else 0
    damping = 0.7 + 0.3 * result.label_confidence
    score = _clamp(round((base + indicator_bonus + urgency_bonus) * damping))
    return score, risk_level_for(score)


def recommended_action(label: str, risk_level: str) -> str:
    if label == "Phishing":
        return "Do not click any links or reply. Report this email as phishing and delete it."
    if label == "Suspicious":
        return "Verify the sender through a separate trusted channel before clicking links or replying."
    if label == "Spam":
        return "Safe to ignore or delete. You can also mark it as spam to improve future filtering."
    return "No action needed. This email appears safe."
