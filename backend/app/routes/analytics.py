from collections import Counter

from fastapi import APIRouter, Request

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("")
def get_analytics(request: Request):
    conn = request.app.state.pipeline.conn
    rows = conn.execute("SELECT label, urgency, notification_action, risk_level FROM emails").fetchall()
    total = len(rows)
    by_label = Counter(r["label"] for r in rows)
    by_urgency = Counter(r["urgency"] for r in rows)
    by_notification_action = Counter(r["notification_action"] for r in rows)
    by_risk_level = Counter(r["risk_level"] for r in rows)
    urgent_count = sum(1 for r in rows if r["urgency"] in ("Urgent", "Critical"))
    return {
        "total": total,
        "safe": by_label.get("Safe", 0),
        "suspicious": by_label.get("Suspicious", 0),
        "phishing": by_label.get("Phishing", 0),
        "spam": by_label.get("Spam", 0),
        "urgent": urgent_count,
        "by_label": dict(by_label),
        "by_urgency": dict(by_urgency),
        "by_notification_action": dict(by_notification_action),
        "by_risk_level": dict(by_risk_level),
    }


@router.get("/model-performance")
def get_model_performance():
    import json
    import os

    metrics_path = os.path.join(os.path.dirname(__file__), "..", "..", "models", "metrics.json")
    if not os.path.exists(metrics_path):
        return {"available": False, "message": "Model has not been trained yet. Run: python -m app.ml.train"}
    with open(metrics_path, encoding="utf-8") as f:
        metrics = json.load(f)
    return {"available": True, "metrics": metrics}
