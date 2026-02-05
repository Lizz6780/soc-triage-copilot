CRITICAL_TECHNIQUES = {
    "T1003",  # Credential Dumping
    "T1059",  # Command Execution
    "T1021",  # Lateral Movement
}

def triage_alert(alert, recent_alerts: int):
    score = 0
    reasons = []

    if alert.severity == "high":
        score += 3
        reasons.append("High severity alert")

    if alert.mitre_technique in CRITICAL_TECHNIQUES:
        score += 3
        reasons.append(f"Critical MITRE technique {alert.mitre_technique}")

    if "prod" in alert.host.lower():
        score += 2
        reasons.append("Production asset impacted")

    if recent_alerts > 2:
        score += 2
        reasons.append("Repeated similar alerts detected")

    # Priority mapping
    if score >= 8:
        priority = "P1"
    elif score >= 5:
        priority = "P2"
    elif score >= 3:
        priority = "P3"
    else:
        priority = "P4"

    confidence = min(score / 10, 1.0)

    return {
        "priority": priority,
        "confidence": round(confidence, 2),
        "reasons": reasons,
        "score": score
    }
