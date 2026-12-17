def test_classify_returns_all_dimensions(classifier):
    result = classifier.classify("Hi, let's catch up for lunch tomorrow.")
    assert result.label in {"Safe", "Suspicious", "Phishing", "Spam"}
    assert result.urgency in {"Critical", "Urgent", "Normal"}
    assert 0.0 <= result.label_confidence <= 1.0
    assert len(result.reasons) >= 1


def test_classify_flags_phishing_text(classifier):
    text = ("URGENT: verify your account now, confirm your password and bank details "
            "at http://192.168.1.44/login or your account will be suspended immediately")
    result = classifier.classify(text, sender="alerts@secure-login-update.com")
    assert result.label in {"Phishing", "Suspicious"}
    assert any("rule" in r.lower() for r in result.reasons) or len(result.indicators) >= 1
