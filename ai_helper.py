"""
ai_helper.py — OFFLINE / RULE-BASED VERSION

No API key, no internet required. Understands MANY different phrasings
of a question by mapping them to "intents" using keyword + synonym lists,
instead of one rigid if/elif chain.

Trade-off: it can only answer about the topics it knows (length, emails,
phones, PAN, Aadhaar, credit cards, API keys, employee IDs, risk, summary).
It can't freely reason about arbitrary content in the document the way an
LLM could.
"""

import re

import detector
import risk_classifier


# ---------------------------------------------------------------
# INTENT DEFINITIONS
# Each intent has a list of trigger words/phrases. If ANY of them
# appear in the user's question (after normalization), that intent
# matches. This is what lets many different phrasings work.
# ---------------------------------------------------------------

INTENTS = {
    "length": [
        "length", "how long", "how big", "size of the document",
        "word count", "character count", "how many characters",
        "how many words", "how many pages"
    ],
    "email": [
        "email", "emails", "e-mail", "mail address", "gmail", "contact mail"
    ],
    "phone": [
        "phone", "phone number", "mobile", "contact number", "cell number"
    ],
    "pan": [
        "pan", "pan number", "pan card", "income tax id"
    ],
    "aadhaar": [
        "aadhaar", "aadhar", "uid", "unique identification number"
    ],
    "credit_card": [
        "credit card", "debit card", "card number", "card details"
    ],
    "employee_id": [
        "employee id", "emp id", "staff id", "employee number"
    ],
    "api_key": [
        "api key", "secret key", "token", "credential"
    ],
    "risk": [
        "risk", "how risky", "danger", "severity", "threat level",
        "how safe", "is it safe", "is this safe"
    ],
    "summary": [
        "summary", "summarize", "overview", "compliance report",
        "give me a summary", "explain the document", "what is this document about"
    ],
    "count_sensitive": [
        "how many sensitive", "total sensitive", "number of detections",
        "how many issues", "how many matches"
    ],
}


def _normalize(question):
    q = question.lower().strip()
    q = re.sub(r"[^\w\s]", " ", q)   # strip punctuation
    q = re.sub(r"\s+", " ", q)
    return q


def _match_intent(question):
    q = _normalize(question)
    best_intent = None
    best_score = 0

    for intent, phrases in INTENTS.items():
        for phrase in phrases:
            if phrase in q:
                # longer phrase match = more confident match
                score = len(phrase.split())
                if score > best_score:
                    best_score = score
                    best_intent = intent

    return best_intent


def generate_compliance_summary(document_text):
    return f"""
Compliance Observations

• Sensitive information detected in document.

Security Risks

• Exposure of personal or confidential information.

Suggested Remediation Steps

• Restrict document access
• Encrypt sensitive files
• Mask personal information

Document Length: {len(document_text)} characters
"""


def answer_question(document_text, question):
    """
    Answers ANY phrasing of a question that falls into one of the known
    intents above. Falls back to a helpful message (with suggestions)
    if nothing matches, instead of a flat "not available".
    """

    if not question or not question.strip():
        return "Please type a question first."

    intent = _match_intent(question)
    detections = detector.detect_sensitive_data(document_text)

    if intent == "length":
        words = len(document_text.split())
        return f"This document has {len(document_text)} characters and approximately {words} words."

    elif intent == "email":
        emails = detections.get("Emails", [])
        if emails:
            return f"Found {len(emails)} email address(es) in the document, e.g. {emails[0]}."
        return "No email addresses were found in the document."

    elif intent == "phone":
        phones = detections.get("Phone Numbers", [])
        if phones:
            return f"Found {len(phones)} phone number(s) in the document."
        return "No phone numbers were found in the document."

    elif intent == "pan":
        pans = detections.get("PAN Numbers", [])
        if pans:
            return f"Found {len(pans)} PAN number(s) in the document. This is sensitive financial identity data."
        return "No PAN numbers were found in the document."

    elif intent == "aadhaar":
        aadhaar = detections.get("Aadhaar Numbers", [])
        if aadhaar:
            return f"Found {len(aadhaar)} Aadhaar number(s) in the document. This is highly sensitive personal data."
        return "No Aadhaar numbers were found in the document."

    elif intent == "credit_card":
        cards = detections.get("Credit Cards", [])
        if cards:
            return f"Found {len(cards)} credit/debit card number(s). This is high-risk financial data."
        return "No credit or debit card numbers were found in the document."

    elif intent == "employee_id":
        emp = detections.get("Employee IDs", [])
        if emp:
            return f"Found {len(emp)} employee ID(s) in the document."
        return "No employee IDs were found in the document."

    elif intent == "api_key":
        keys = detections.get("API Keys", [])
        if keys:
            return f"Found {len(keys)} API key/credential reference(s) — these should be removed or rotated immediately."
        return "No API keys or credentials were found in the document."

    elif intent == "risk":
        risk = risk_classifier.classify_risk(detections)
        return f"This document is classified as {risk} based on the type and amount of sensitive data found."

    elif intent == "count_sensitive":
        total = sum(len(v) for v in detections.values())
        return f"A total of {total} sensitive data item(s) were detected across all categories."

    elif intent == "summary":
        risk = risk_classifier.classify_risk(detections)
        total = sum(len(v) for v in detections.values())
        return (f"This document contains {total} sensitive data item(s) and is classified as {risk}. "
                f"Click 'Generate Compliance Summary' above for the full breakdown.")

    else:
        return (
            "I couldn't match that to something I track yet. "
            "Try asking about: document length, emails, phone numbers, "
            "PAN numbers, Aadhaar numbers, credit cards, employee IDs, "
            "API keys, risk level, or a summary."
        )
