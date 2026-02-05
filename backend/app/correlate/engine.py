from datetime import timedelta

TIME_WINDOW_MINUTES = 15

def correlate_alert(alert, all_alerts):
    related = []

    for a in all_alerts:
        if a.id == alert.id:
            continue

        # Time window correlation
        if abs((a.timestamp - alert.timestamp).total_seconds()) > TIME_WINDOW_MINUTES * 60:
            continue

        # MITRE or host correlation
        if (
            a.mitre_technique == alert.mitre_technique
            or a.host == alert.host
        ):
            related.append(a)

    # Kill-chain inference
    kill_chain_stages = set()
    for a in related:
        if a.mitre_technique:
            kill_chain_stages.add(a.mitre_technique)

    return {
        "correlated": len(related) > 0,
        "related_count": len(related),
        "related_alerts": [a.id for a in related],
        "kill_chain_indicators": list(kill_chain_stages)
    }
