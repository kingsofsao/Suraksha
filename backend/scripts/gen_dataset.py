"""One-off generator for backend/data/sample_training_data.csv (synthetic, bundled MVP data)."""
import csv
import random

random.seed(42)

SAFE_SUBJECTS = [
    "Team meeting notes from {day}",
    "Lunch plans for {day}",
    "Project update: {topic}",
    "Thanks for your help with {topic}",
    "Weekly newsletter: {topic}",
    "Photos from the {topic} event",
    "Quick question about {topic}",
    "Following up on {topic}",
]
SAFE_BODIES = [
    "Hi, just wanted to share the notes from our {day} meeting about {topic}. Let me know if I missed anything.",
    "Hey, are you free for lunch on {day}? I wanted to catch up about {topic}.",
    "Here is the latest update on {topic}. Things are progressing well and we are on schedule.",
    "Thank you so much for helping me with {topic} last week, it really made a difference.",
    "Attached is this week's newsletter covering {topic} and other team news.",
    "Sharing a few photos from the {topic} gathering, hope you enjoy them.",
    "I had a quick question about {topic}, do you have a few minutes this week?",
    "Just following up on {topic} from our last conversation, no rush at all.",
]

URGENT_LEGIT_SUBJECTS = [
    "Exam schedule released for {topic}",
    "Internship offer update",
    "Meeting invitation: {topic} tomorrow",
    "Payment due reminder for {topic}",
    "Important announcement about {topic}",
    "Action required: submit {topic} by Friday",
]
URGENT_LEGIT_BODIES = [
    "The exam schedule for {topic} has been released, please check the portal and prepare accordingly by {day}.",
    "We are pleased to update you on your internship application for {topic}, please respond by {day}.",
    "You are invited to a meeting about {topic} tomorrow at 10am, please confirm your attendance.",
    "This is a reminder that payment for {topic} is due by {day}, please complete it to avoid late fees.",
    "Important announcement regarding {topic}: please read carefully and respond before {day}.",
    "Action required: please submit your {topic} report by Friday, this is time sensitive.",
]

SPAM_SUBJECTS = [
    "Limited time offer on {topic}!!!",
    "You won a prize - claim {topic} now",
    "Huge discount on {topic} today only",
    "Unbelievable deal: {topic} 70% off",
]
SPAM_BODIES = [
    "Buy now and save big on {topic}! Limited time offer, unsubscribe anytime, act now before it's gone.",
    "Congratulations! You have been selected to win {topic}. Click here to claim your free prize now.",
    "Huge discount sale on {topic} today only, % off everything, unsubscribe link below.",
    "This is the deal of a lifetime on {topic}, 70% off, limited stock, act now, unsubscribe at any time.",
]

PHISH_SUBJECTS = [
    "Urgent: verify your account now",
    "Your account will be suspended",
    "Security alert: confirm your password",
    "Action needed: unusual sign-in detected",
]
PHISH_BODIES = [
    "URGENT: your account will be suspended unless you verify your account immediately. Click http://192.168.1.{n}/login and confirm your password now.",
    "We detected unusual activity on your account. Please confirm your password and bank details immediately at http://secure-{topic}-login.{n}.com or your account will be suspended.",
    "Security alert: verify your account now by clicking this link and entering your ssn and password, or your access will be suspended immediately.",
    "Your account requires immediate verification. Click here to confirm your password and billing details before it is suspended within 24 hours.",
]

SUSPICIOUS_SUBJECTS = [
    "Please review this invoice",
    "Re: your recent order",
    "Confirm shipping details",
    "Action requested on document",
]
SUSPICIOUS_BODIES = [
    "Please review the attached invoice and confirm the payment details at your earliest convenience, reply with your account information.",
    "Regarding your recent order, please confirm your shipping address and card details to avoid delay, click the link below.",
    "We need you to confirm your shipping details and verify your identity by replying with your full name and date of birth.",
    "Please review and sign the attached document urgently, and reply with your login credentials to confirm receipt.",
]

TOPICS = ["the budget", "the conference", "the new office", "client onboarding", "the product launch",
          "quarterly review", "the hackathon", "the internship program", "the semester exam", "the invoice"]
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "next week"]

rows = []

def add(n, subjects, bodies, label, urgency, risk_hint_rows_extra=None):
    for i in range(n):
        subj_t = random.choice(subjects)
        body_t = random.choice(bodies)
        topic = random.choice(TOPICS)
        day = random.choice(DAYS)
        num = random.randint(1, 250)
        subject = subj_t.format(topic=topic, day=day)
        body = body_t.format(topic=topic, day=day, n=num)
        text = f"{subject}. {body}"
        rows.append((text, label, urgency))

# Safe + Normal urgency (bulk)
add(22, SAFE_SUBJECTS, SAFE_BODIES, "Safe", "Normal")
# Safe + Urgent/Critical (legit urgent emails - proves urgency independent of risk)
add(14, URGENT_LEGIT_SUBJECTS, URGENT_LEGIT_BODIES, "Safe", "Urgent")
add(6, URGENT_LEGIT_SUBJECTS, URGENT_LEGIT_BODIES, "Safe", "Critical")
# Spam, mostly Normal urgency
add(18, SPAM_SUBJECTS, SPAM_BODIES, "Spam", "Normal")
add(4, SPAM_SUBJECTS, SPAM_BODIES, "Spam", "Urgent")
# Phishing, mostly Critical/Urgent (manipulative urgency), a few Normal to avoid 100% collinearity
add(16, PHISH_SUBJECTS, PHISH_BODIES, "Phishing", "Critical")
add(6, PHISH_SUBJECTS, PHISH_BODIES, "Phishing", "Urgent")
add(4, PHISH_SUBJECTS, PHISH_BODIES, "Phishing", "Normal")
# Suspicious, mixed urgency
add(12, SUSPICIOUS_SUBJECTS, SUSPICIOUS_BODIES, "Suspicious", "Urgent")
add(8, SUSPICIOUS_SUBJECTS, SUSPICIOUS_BODIES, "Suspicious", "Normal")
add(4, SUSPICIOUS_SUBJECTS, SUSPICIOUS_BODIES, "Suspicious", "Critical")

random.shuffle(rows)

with open("backend/data/sample_training_data.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["text", "label", "urgency"])
    w.writerows(rows)

print(f"wrote {len(rows)} rows")
