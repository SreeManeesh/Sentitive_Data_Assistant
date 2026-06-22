"""
ai_helper.py — OFFLINE / RULE-BASED VERSION

No API key, no internet required. Understands MANY different phrasings
of a question by mapping them to "intents" using keyword + synonym lists,
instead of one rigid if/elif chain.

Trade-off: it can only answer about the topics it knows. It can't freely
reason about arbitrary content the way an LLM could — but every answer
it gives is grounded in actual detections from the document.
"""

import re

import detector
import risk_classifier


# ---------------------------------------------------------------
# INTENT DEFINITIONS
# Each intent has a list of trigger words/phrases. If ANY of them
# appear in the user's question (after normalisation), that intent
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
    "bank": [
        "bank", "bank account", "account number", "ifsc", "ifsc code",
        "bank details", "bank information"
    ],
    "password": [
        "password", "passwd", "secret", "credentials", "login details"
    ],
    "confidential": [
        "confidential", "restricted", "proprietary", "top secret",
        "internal only", "classified"
    ],
    "employee_id": [
        "employee id", "emp id", "staff id", "employee number"
    ],
    "api_key": [
        "api key", "api keys", "token", "credential", "secret key"
    ],
    "risk": [
        "risk", "how risky", "danger", "severity", "threat level",
        "how safe", "is it safe", "is this safe"
    ],
    "compliance_risk": [
        "compliance risk", "what compliance", "which regulation",
        "regulatory", "gdpr", "dpdp", "legal risk", "what are the risks",
        "compliance issues", "what risks are identified"
    ],
    "list_sensitive": [
        "what sensitive data", "what data was found", "what was detected",
        "show me the sensitive", "list sensitive", "which data types",
        "what sensitive information", "what kind of data"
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
    q = re.sub(r"[^\w\s]", " ", q)
    q = re.sub(r"\s+", " ", q)
    return q


def _match_intent(question):
    q = _normalize(question)
    best_intent = None
    best_score = 0

    for intent, phrases in INTENTS.items():
        for phrase in phrases:
            if phrase in q:
                # longer phrase = more confident match
                score = len(phrase.split())
                if score > best_score:
                    best_score = score
                    best_intent = intent

    return best_intent


# ---------------------------------------------------------------
# DYNAMIC COMPLIANCE SUMMARY
# Now reads actual detections so every report reflects the real
# contents of the uploaded document, not a hardcoded template.
# ---------------------------------------------------------------

def generate_compliance_summary(document_text, detections=None):
    """
    Generates a structured compliance report based on what was actually
    detected in the document.

    Parameters
    ----------
    document_text : str
        The raw text extracted from the uploaded file.
    detections : dict, optional
        Pre-computed detections dict from detector.detect_sensitive_data().
        If not supplied, the document is scanned here to avoid double work.
    """
    if detections is None:
        detections = detector.detect_sensitive_data(document_text)

    found = {k: v for k, v in detections.items() if v}

    # --- Compliance Observations: one bullet per detected category ---
    if found:
        obs_lines = "\n".join(
            f"• {cat}: {len(matches)} instance(s) detected"
            for cat, matches in found.items()
        )
    else:
        obs_lines = "• No sensitive data detected in this document."

    # --- Security Risks: driven by what was found ---
    risks = []
    if detections.get("PAN Numbers") or detections.get("Aadhaar Numbers"):
        risks.append("• Government identity data (PAN / Aadhaar) exposed — falls under India's DPDP Act")
    if detections.get("Credit Cards") or detections.get("Bank Account Numbers") or detections.get("IFSC Codes"):
        risks.append("• Financial account data exposed — risk of fraud and regulatory non-compliance")
    if detections.get("API Keys") or detections.get("Passwords"):
        risks.append("• Credentials / secrets exposed — immediate rotation required to prevent unauthorised access")
    if detections.get("Emails") or detections.get("Phone Numbers"):
        risks.append("• Contact data present — potential phishing or spam vector if document is shared externally")
    if detections.get("Employee IDs"):
        risks.append("• Employee identifiers exposed — could be used for internal system enumeration")
    if detections.get("Confidential Markers"):
        risks.append("• Document contains confidentiality markers — verify distribution controls are in place")
    if not risks:
        risks.append("• No critical security risks identified based on current detections.")

    risk_lines = "\n".join(risks)

    # --- Remediation: only include steps relevant to what was found ---
    remediation = ["• Restrict document access to authorised personnel only"]
    if found:
        remediation.append("• Encrypt sensitive files at rest and in transit")
        remediation.append("• Mask or redact sensitive values before sharing this document externally")
    if detections.get("API Keys") or detections.get("Passwords"):
        remediation.append("• Rotate all exposed API keys and passwords immediately")
    if detections.get("PAN Numbers") or detections.get("Aadhaar Numbers") or detections.get("Credit Cards"):
        remediation.append("• Report exposure to your Data Protection Officer (DPO) per DPDP / GDPR obligations")
    remediation_lines = "\n".join(remediation)

    return f"""Compliance Observations

{obs_lines}

Security Risks

{risk_lines}

Suggested Remediation Steps

{remediation_lines}

Document Length: {len(document_text)} characters"""


# ---------------------------------------------------------------
# QUESTION ANSWERING
# ---------------------------------------------------------------

def answer_question(document_text, question):
    """
    Answers ANY phrasing of a question that falls into one of the known
    intents above. Falls back to a helpful message (with suggestions)
    if nothing matches.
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

    elif intent == "bank":
        accounts = detections.get("Bank Account Numbers", [])
        ifsc = detections.get("IFSC Codes", [])
        parts = []
        if accounts:
            parts.append(f"{len(accounts)} bank account number(s)")
        if ifsc:
            parts.append(f"{len(ifsc)} IFSC code(s)")
        if parts:
            return f"Found {' and '.join(parts)} in the document. This is sensitive financial data."
        return "No bank account numbers or IFSC codes were found in the document."

    elif intent == "password":
        passwords = detections.get("Passwords", [])
        if passwords:
            return (f"Found {len(passwords)} password/secret reference(s) in the document. "
                    f"These should be removed and rotated immediately.")
        return "No passwords or secrets were found in the document."

    elif intent == "confidential":
        markers = detections.get("Confidential Markers", [])
        if markers:
            unique = list(set(m.lower() for m in markers))
            return (f"Found {len(markers)} confidentiality marker(s) in the document "
                    f"(e.g. {', '.join(unique[:3])}). Ensure distribution controls are enforced.")
        return "No explicit confidentiality markers were found in the document."

    elif intent == "employee_id":
        emp = detections.get("Employee IDs", [])
        if emp:
            return f"Found {len(emp)} employee ID(s) in the document."
        return "No employee IDs were found in the document."

    elif intent == "api_key":
        keys = detections.get("API Keys", [])
        if keys:
            return (f"Found {len(keys)} API key/credential reference(s) — "
                    f"these should be removed or rotated immediately.")
        return "No API keys or credentials were found in the document."

    elif intent == "risk":
        risk = risk_classifier.classify_risk(detections)
        return f"This document is classified as {risk} based on the type and amount of sensitive data found."

    elif intent == "compliance_risk":
        risk = risk_classifier.classify_risk(detections)
        found_cats = [k for k, v in detections.items() if v]
        if found_cats:
            detail = ", ".join(found_cats)
            dpdp_cats = {"PAN Numbers", "Aadhaar Numbers", "Credit Cards", "Bank Account Numbers"}
            if dpdp_cats & set(found_cats):
                regulation = ("Under India's Digital Personal Data Protection (DPDP) Act, "
                              "Aadhaar and PAN data are classified as sensitive personal data "
                              "and require explicit consent and breach notification.")
            else:
                regulation = ("Contact and organisational data may still be subject to "
                              "internal data governance policies.")
            return (f"Risk level: {risk}. Detected sensitive categories: {detail}. "
                    f"{regulation}")
        return f"Risk level: {risk}. No sensitive data categories were detected in this document."

    elif intent == "list_sensitive":
        found = {k: v for k, v in detections.items() if v}
        if not found:
            return "No sensitive data was detected in this document."
        lines = [f"• {cat}: {len(matches)} match(es)" for cat, matches in found.items()]
        return "Detected sensitive data categories:\n" + "\n".join(lines)

    elif intent == "count_sensitive":
        total = sum(len(v) for v in detections.values())
        return f"A total of {total} sensitive data item(s) were detected across all categories."

    elif intent == "summary":
        risk = risk_classifier.classify_risk(detections)
        total = sum(len(v) for v in detections.values())
        found_cats = [k for k, v in detections.items() if v]
        cats_str = ", ".join(found_cats) if found_cats else "none"
        return (f"This document contains {total} sensitive data item(s) across the following "
                f"categories: {cats_str}. Overall risk: {risk}. "
                f"Click 'Generate Compliance Summary' above for the full breakdown.")

    else:
        return (
            "I couldn't match that to a topic I track yet. "
            "Try asking about: document length, emails, phone numbers, PAN numbers, "
            "Aadhaar numbers, credit cards, bank account numbers, passwords, "
            "API keys, employee IDs, confidential markers, risk level, "
            "compliance risks, or a summary."
        )
