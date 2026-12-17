"""Combines the two ML models with the rule-based threat layer into one
explainable result. Per spec: never auto-declare an email Safe just because
no single signal fired -- Safe is only chosen when nothing raised a flag."""
import os
from dataclasses import dataclass, field

import joblib

from app.ml.rules import rule_based_risk_hint, rule_based_promo_hint, rule_based_urgency_hint


@dataclass
class ClassificationResult:
    label: str
    label_confidence: float
    urgency: str
    urgency_confidence: float
    reasons: list[str] = field(default_factory=list)
    indicators: list[str] = field(default_factory=list)


class Classifier:
    def __init__(self, models_dir: str = "backend/models"):
        self.label_model = joblib.load(os.path.join(models_dir, "label_model.joblib"))
        self.urgency_model = joblib.load(os.path.join(models_dir, "urgency_model.joblib"))

    def _predict(self, model, text: str) -> tuple[str, float]:
        proba = model.predict_proba([text])[0]
        classes = model.classes_
        best_idx = proba.argmax()
        return classes[best_idx], float(proba[best_idx])

    def classify(self, text: str, sender: str = "") -> ClassificationResult:
        label, label_conf = self._predict(self.label_model, text)
        urgency, urgency_conf = self._predict(self.urgency_model, text)

        reasons = [
            f"ML model predicted label='{label}' with {label_conf:.0%} confidence",
            f"ML model predicted urgency='{urgency}' with {urgency_conf:.0%} confidence",
        ]

        risk_hint, indicators = rule_based_risk_hint(text, sender)
        if risk_hint is not None and label in ("Safe", "Suspicious") and label_conf < 0.75:
            if risk_hint != label:
                reasons.append(
                    f"Rule-based threat analysis overrode label to '{risk_hint}' "
                    f"(ML confidence was only {label_conf:.0%})"
                )
                label = risk_hint
                label_conf = max(label_conf, 0.7)
        elif risk_hint is not None:
            reasons.append(f"Rule-based threat analysis also flagged this as '{risk_hint}'-like")

        if label in ("Safe",) and rule_based_promo_hint(text) and label_conf < 0.75:
            reasons.append("Rule-based analysis detected promotional language, overriding label to 'Spam'")
            label = "Spam"
            label_conf = max(label_conf, 0.65)

        urgency_hint = rule_based_urgency_hint(text)
        if urgency_hint is not None and urgency_conf < 0.6:
            reasons.append(
                f"Rule-based urgency language ('deadline'/'urgent'-style phrases) raised urgency to '{urgency_hint}'"
            )
            urgency = urgency_hint
            urgency_conf = max(urgency_conf, 0.65)

        if not indicators:
            indicators.append("No specific phishing/spam indicators detected by rule-based analysis")

        return ClassificationResult(
            label=label,
            label_confidence=label_conf,
            urgency=urgency,
            urgency_confidence=urgency_conf,
            reasons=reasons,
            indicators=indicators,
        )
