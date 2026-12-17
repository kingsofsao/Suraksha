import itertools

from app.engine.risk import score_risk, risk_level_for
from app.ml.classifier import ClassificationResult


def _result(label, urgency="Normal", confidence=0.8, n_indicators=0):
    return ClassificationResult(
        label=label, label_confidence=confidence, urgency=urgency, urgency_confidence=0.8,
        reasons=[], indicators=["x"] * n_indicators,
    )


def test_phishing_scores_high():
    score, level = score_risk(_result("Phishing", confidence=0.9, n_indicators=2))
    assert score >= 70
    assert level in ("High", "Critical")


def test_safe_scores_low():
    score, level = score_risk(_result("Safe", confidence=0.9))
    assert score <= 24
    assert level == "Low"


def test_score_is_always_in_0_100_range():
    for label, urgency in itertools.product(["Safe", "Suspicious", "Phishing", "Spam"], ["Critical", "Urgent", "Normal"]):
        score, level = score_risk(_result(label, urgency=urgency, confidence=0.5, n_indicators=3))
        assert 0 <= score <= 100
        assert level in ("Low", "Moderate", "High", "Critical")


def test_risk_level_thresholds():
    assert risk_level_for(0) == "Low"
    assert risk_level_for(24) == "Low"
    assert risk_level_for(25) == "Moderate"
    assert risk_level_for(49) == "Moderate"
    assert risk_level_for(50) == "High"
    assert risk_level_for(74) == "High"
    assert risk_level_for(75) == "Critical"
    assert risk_level_for(100) == "Critical"
