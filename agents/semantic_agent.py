def semantic_agent(state):
    issues = []

    data = state["input_data"]

    if "amount" in data and data["amount"] < 0:
        issues.append("Amount should not be negative")

    return {**state, "semantic_issues": issues}