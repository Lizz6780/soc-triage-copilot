def generate_explanation(alert, triage, correlation):
    explanation = []

    # Priority reasoning
    explanation.append(
        f"This alert was classified as {triage['priority']} "
        f"with a confidence score of {triage['confidence']}."
    )

    # Triage reasons
    if triage["reasons"]:
        explanation.append(
            "Escalation reasons include: " + ", ".join(triage["reasons"]) + "."
        )

    # Correlation context
    if correlation["correlated"]:
        explanation.append(
            f"The alert correlates with {correlation['related_count']} "
            f"other alert(s) within the same time window."
        )

    # Kill-chain insight
    if correlation["kill_chain_indicators"]:
        explanation.append(
            "Observed techniques suggest possible attack progression involving: "
            + ", ".join(correlation["kill_chain_indicators"]) + "."
        )

    return " ".join(explanation)
