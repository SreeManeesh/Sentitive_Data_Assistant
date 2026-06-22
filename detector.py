import re


def detect_sensitive_data(text):
    """
    Scans text for sensitive data categories and returns a dict of
    category -> list of matches.

    Detection order matters for conflict resolution:
    1. Credit Cards are detected and masked first so their digits
       cannot also match Aadhaar Numbers.
    2. Bank Account Numbers (9-18 raw digits) are detected and masked
       next so they don't bleed into Aadhaar detection either.
    3. All remaining patterns run on the progressively masked text.
    """

    patterns = {
        "Emails":                  r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "Phone Numbers":           r"\b[6-9]\d{9}\b",
        "PAN Numbers":             r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
        "Credit Cards":            r"\b(?:\d{4}[ -]?){3}\d{4}\b",
        "Bank Account Numbers":    r"\b\d{9,18}\b",
        "IFSC Codes":              r"\b[A-Z]{4}0[A-Z0-9]{6}\b",
        "Aadhaar Numbers":         r"\b\d{4}\s\d{4}\s\d{4}\b",
        "Employee IDs":            r"\bEMP\d+\b",
        "API Keys":                r"(?i)(api[_-]?key\s*[:=]\s*\S+)",
        "Passwords":               r"(?i)(password|passwd|secret|pwd)\s*[:=]\s*\S+",
        "Confidential Markers":    r"(?i)\b(confidential|top secret|proprietary|internal only|restricted|do not distribute)\b",
    }

    # Categories whose matched spans should be masked before subsequent
    # patterns run, to prevent the same digits matching multiple rules.
    MASK_AFTER = {"Credit Cards", "Bank Account Numbers"}

    detections = {}
    working_text = text

    for category, pattern in patterns.items():
        matches = re.findall(pattern, working_text)
        detections[category] = matches

        if category in MASK_AFTER and matches:
            masked = []
            last_end = 0
            for m in re.finditer(pattern, working_text):
                start, end = m.span()
                masked.append(working_text[last_end:start])
                masked.append("#" * (end - start))
                last_end = end
            masked.append(working_text[last_end:])
            working_text = "".join(masked)

    return detections
