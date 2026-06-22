import re


def detect_sensitive_data(text):
    """
    Scans text for sensitive data categories and returns a dict of
    category -> list of matches.

    Credit Cards are detected before Aadhaar Numbers, and any matched
    credit card span is masked out before the Aadhaar pattern runs.
    This stops the first 12 digits of a 16-digit, space-separated
    credit card number from also being picked up as an Aadhaar number.
    """

    patterns = {
        "Emails": r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}",
        "Phone Numbers": r"\b[6-9]\d{9}\b",
        "PAN Numbers": r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
        "Credit Cards": r"\b(?:\d{4}[ -]?){3}\d{4}\b",
        "Aadhaar Numbers": r"\b\d{4}\s\d{4}\s\d{4}\b",
        "Employee IDs": r"\bEMP\d+\b",
        "API Keys": r"(?i)(api[_-]?key\s*[:=]\s*\S+)"
    }

    detections = {}
    working_text = text

    for category, pattern in patterns.items():

        matches = re.findall(pattern, working_text)
        detections[category] = matches

        if category == "Credit Cards" and matches:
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