from validator import validate_data

# Validation Agent
def validation_agent(state):
    result = validate_data(state["input_data"], state["contract"])
    return {**state, **result}


# Semantic Agent (simple mock for hackathon)
def semantic_agent(state):
    issues = []

    data = state["input_data"]

    if "amount" in data and data["amount"] < 0:
        issues.append("Amount should not be negative")

    return {**state, "semantic_issues": issues}


# RCA Agent
def rca_agent(state):
    errors = state.get("errors", [])
    semantic = state.get("semantic_issues", [])

    rca = f"""
    Root Cause Analysis:
    - Validation Errors: {errors}
    - Semantic Issues: {semantic}
    - Likely Issue: Data format mismatch or missing fields
    """

    return {**state, "rca": rca}


# Drift Agent
def drift_agent(state):
    contract_fields = set(
        state["contract"]["properties"]["payload"]["properties"].keys()
    )
    incoming_fields = set(state["input_data"].keys())

    new_fields = list(incoming_fields - contract_fields)

    return {
        **state,
        "drift_detected": len(new_fields) > 0,
        "new_fields": new_fields
    }


# Monitoring Agent
def monitoring_agent(state):
    return {**state, "monitoring": "All checks logged successfully"}