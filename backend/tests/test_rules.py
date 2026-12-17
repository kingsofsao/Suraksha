from app.ml.rules import rule_based_risk_hint, rule_based_urgency_hint, rule_based_promo_hint, extract_rule_features


def test_rule_based_risk_hint_flags_phishing_language():
    text = ("URGENT: verify your account now, confirm your password and bank details "
            "at http://192.168.1.44/login or your account will be suspended")
    hint, indicators = rule_based_risk_hint(text)
    assert hint == "Phishing"
    assert len(indicators) >= 1


def test_rule_based_risk_hint_returns_none_for_normal_text():
    hint, indicators = rule_based_risk_hint("Hey, are you free for lunch on Friday to catch up about the budget?")
    assert hint is None


def test_rule_based_urgency_hint_flags_urgent_language():
    assert rule_based_urgency_hint("Please respond by Friday, this is time sensitive and action required.") in ("Urgent", "Critical")


def test_rule_based_promo_hint_detects_spam_language():
    assert rule_based_promo_hint("Huge discount, % off everything, limited time offer, unsubscribe anytime") is True


def test_rule_based_risk_hint_flags_gift_card_bec_scam():
    text = ("Hi, are you available right now? I need you to purchase gift cards "
            "and send me the codes. Please keep this confidential.")
    hint, indicators = rule_based_risk_hint(text)
    assert hint in ("Phishing", "Suspicious")
    assert any("business-email-compromise" in i for i in indicators)


def test_rule_based_risk_hint_flags_brand_mismatch():
    text = "Your Amazon order has an issue, please confirm your account to resolve it."
    hint, indicators = rule_based_risk_hint(text, sender="support@random-mail-service.net")
    assert any("amazon" in i for i in indicators)


def test_extract_rule_features_detects_shortened_url():
    f = extract_rule_features("Check this out: https://bit.ly/abc123")
    assert f["has_shortened_url"] is True


def test_extract_rule_features_no_brand_mismatch_for_legitimate_sender():
    f = extract_rule_features("Your Amazon order has shipped.", sender="ship-confirm@amazon.com")
    assert f["brand_mismatch"] is None
