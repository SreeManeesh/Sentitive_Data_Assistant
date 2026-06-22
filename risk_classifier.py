def classify_risk(detections):
    """
    Scores all detected categories and returns one of:
      "High Risk"   — government / financial / credential data found
      "Medium Risk" — contact or organisational data found (>2 matches)
      "Low Risk"    — nothing significant detected

    Every category returned by detector.py is now factored in.
    """

    high_risk_count = (
        len(detections.get("PAN Numbers", [])) +
        len(detections.get("Aadhaar Numbers", [])) +
        len(detections.get("Credit Cards", [])) +
        len(detections.get("Bank Account Numbers", [])) +
        len(detections.get("IFSC Codes", [])) +
        len(detections.get("API Keys", [])) +          # was missing before
        len(detections.get("Passwords", []))            # new category
    )

    medium_risk_count = (
        len(detections.get("Emails", [])) +
        len(detections.get("Phone Numbers", [])) +
        len(detections.get("Employee IDs", [])) +       # was missing before
        len(detections.get("Confidential Markers", []))  # new category
    )

    if high_risk_count > 0:
        return "High Risk"
    elif medium_risk_count > 2:
        return "Medium Risk"
    else:
        return "Low Risk"
