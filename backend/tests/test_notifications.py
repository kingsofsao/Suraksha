from app.engine.notifications import decide_notification


def test_phishing_triggers_security_alert():
    assert decide_notification("Phishing", "Critical", "Critical").action == "security_alert"


def test_suspicious_triggers_warning():
    assert decide_notification("Suspicious", "High", "Normal").action == "warning"


def test_spam_triggers_spam_folder():
    assert decide_notification("Spam", "Low", "Normal").action == "spam_folder"


def test_safe_urgent_triggers_priority():
    assert decide_notification("Safe", "Low", "Urgent").action == "priority"


def test_safe_normal_triggers_normal_inbox():
    assert decide_notification("Safe", "Low", "Normal").action == "normal"
