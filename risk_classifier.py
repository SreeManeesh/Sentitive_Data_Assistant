def classify_risk(detections):

    high_risk = (
        len(detections.get("PAN Numbers", [])) +
        len(detections.get("Aadhaar Numbers", [])) +
        len(detections.get("Credit Cards", []))
    )

    medium_risk = (
        len(detections.get("Emails", [])) +
        len(detections.get("Phone Numbers", []))
    )

    if high_risk > 0:
        return "High Risk"

    elif medium_risk > 2:
        return "Medium Risk"

    else:
        return "Low Risk"
