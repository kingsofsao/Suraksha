"""Rule-based multi-layer threat detection: sender/domain heuristics, URL
analysis, phishing/urgency language. Combined with the ML classifier in
classifier.py so neither signal alone has to carry the whole decision."""
import re

PHISHING_PHRASES = [
    "verify your account", "confirm your password", "confirm your account",
    "account will be suspended", "account has been suspended", "click here to",
    "bank details", "ssn", "social security", "billing details", "card details",
    "unusual activity", "unusual sign-in", "confirm your identity",
]
URGENCY_PHRASES = [
    "urgent", "immediately", "act now", "respond by", "deadline", "asap",
    "action required", "action needed", "time sensitive", "within 24 hours",
    "before it's gone", "expires today",
]
PROMO_PHRASES = [
    "% off", "limited time", "unsubscribe", "discount", "sale", "free gift",
    "claim your prize", "congratulations! you", "deal of a lifetime",
]
# business-email-compromise / gift-card / wire-fraud language
BEC_PHRASES = [
    "gift card", "itunes card", "google play card", "wire transfer",
    "wire the funds", "purchase gift cards", "send the payment to the following account",
    "update your banking details", "change of payment account", "new account number for payment",
    "keep this confidential", "handle this discreetly", "are you available right now",
]
RAW_IP_URL_RE = re.compile(r"https?://\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}")
URL_RE = re.compile(r"https?://[^\s]+")
URL_SHORTENER_RE = re.compile(
    r"https?://(bit\.ly|tinyurl\.com|goo\.gl|t\.co|ow\.ly|is\.gd|buff\.ly|rb\.gy)/",
    re.IGNORECASE,
)
SUSPICIOUS_DOMAIN_HINTS = [
    "login", "secure-", "-secure", "verify", "update-", "-update", "account-",
]
# look-alike patterns for common brand impersonation (digit/letter swaps)
LOOKALIKE_RE = re.compile(r"paypa1|amaz0n|micr0soft|g00gle|app1e", re.IGNORECASE)
# brand name mentioned in the message -> the domain that brand actually sends from
BRAND_DOMAINS = {
    "paypal": "paypal.com",
    "amazon": "amazon.com",
    "microsoft": "microsoft.com",
    "apple": "apple.com",
    "google": "google.com",
    "netflix": "netflix.com",
    "facebook": "facebook.com",
    "linkedin": "linkedin.com",
}


def _sender_domain(sender: str) -> str:
    return sender.lower().rsplit("@", 1)[-1] if "@" in sender else ""


def _brand_mismatch(text_lower: str, sender: str) -> str | None:
    """A brand is named in the message but the sender's domain isn't that
    brand's own domain -- a classic impersonation signal."""
    domain = _sender_domain(sender)
    for brand, real_domain in BRAND_DOMAINS.items():
        if brand in text_lower and real_domain not in domain:
            return brand
    return None


def _count_hits(text_lower: str, phrases: list[str]) -> int:
    return sum(1 for p in phrases if p in text_lower)


def extract_rule_features(text: str, sender: str = "") -> dict:
    text_lower = text.lower()
    sender_lower = sender.lower()
    urls = URL_RE.findall(text)
    letters = [c for c in text if c.isalpha()]
    return {
        "phishing_hits": _count_hits(text_lower, PHISHING_PHRASES),
        "urgency_hits": _count_hits(text_lower, URGENCY_PHRASES),
        "promo_hits": _count_hits(text_lower, PROMO_PHRASES),
        "bec_hits": _count_hits(text_lower, BEC_PHRASES),
        "has_raw_ip_url": bool(RAW_IP_URL_RE.search(text)),
        "has_shortened_url": bool(URL_SHORTENER_RE.search(text)),
        "has_suspicious_domain_hint": any(h in sender_lower or h in text_lower for h in SUSPICIOUS_DOMAIN_HINTS),
        "has_lookalike_domain": bool(LOOKALIKE_RE.search(sender) or LOOKALIKE_RE.search(text)),
        "brand_mismatch": _brand_mismatch(text_lower, sender),
        "url_count": len(urls),
        "exclamation_count": text.count("!"),
        "all_caps_ratio": (sum(1 for c in letters if c.isupper()) / len(letters)) if letters else 0.0,
    }


def rule_based_risk_hint(text: str, sender: str = "") -> tuple[str | None, list[str]]:
    """Returns (label hint among Phishing/Suspicious/None, indicator strings)."""
    f = extract_rule_features(text, sender)
    indicators = []
    score = 0
    if f["phishing_hits"] >= 1:
        indicators.append(f"Contains {f['phishing_hits']} phishing-style phrase(s) (e.g. 'verify your account')")
        score += f["phishing_hits"]
    if f["has_raw_ip_url"]:
        indicators.append("Link points to a raw IP address instead of a domain name")
        score += 2
    if f["has_suspicious_domain_hint"]:
        indicators.append("Sender or link domain contains suspicious words like 'secure-' or 'login'")
        score += 1
    if f["has_lookalike_domain"]:
        indicators.append("Sender domain looks like it is impersonating a known brand")
        score += 2
    if f["brand_mismatch"]:
        indicators.append(f"Mentions '{f['brand_mismatch']}' but was not sent from that company's domain")
        score += 2
    if f["bec_hits"] >= 1:
        indicators.append(f"Contains {f['bec_hits']} business-email-compromise phrase(s) (e.g. gift cards, wire transfer, banking-detail changes)")
        score += 2 * f["bec_hits"]
    if f["has_shortened_url"]:
        indicators.append("Link uses a URL shortener, which can hide the real destination")
        score += 1
    if score >= 3:
        return "Phishing", indicators
    if score >= 1:
        return "Suspicious", indicators
    return None, indicators


def rule_based_promo_hint(text: str) -> bool:
    f = extract_rule_features(text)
    return f["promo_hits"] >= 2


def rule_based_urgency_hint(text: str) -> str | None:
    f = extract_rule_features(text)
    if f["urgency_hits"] >= 2:
        return "Critical"
    if f["urgency_hits"] == 1:
        return "Urgent"
    return None
