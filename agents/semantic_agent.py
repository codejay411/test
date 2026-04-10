def semantic_agent(state):
    data = state.get("input_data", {})
    issues = []

    # 🔹 Rule 1: Amount should not be negative
    if "amount" in data:
        try:
            if float(data["amount"]) < 0:
                issues.append({
                    "field": "amount",
                    "issue": "Amount should not be negative"
                })
        except:
            issues.append({
                "field": "amount",
                "issue": "Amount must be a valid number"
            })

    # 🔹 Rule 2: datasetName should not be empty
    if "datasetName" in data:
        if not str(data["datasetName"]).strip():
            issues.append({
                "field": "datasetName",
                "issue": "datasetName cannot be empty"
            })

    # 🔹 Rule 3: informationClassification sanity check
    if "informationClassification" in data:
        val = str(data["informationClassification"]).lower()
        allowed = ["confidential", "internal use", "public"]

        if val not in allowed:
            issues.append({
                "field": "informationClassification",
                "issue": f"Invalid classification value: {data['informationClassification']}"
            })

    # 🔹 Rule 4: amount too large (business logic)
    if "amount" in data:
        try:
            if float(data["amount"]) > 1_000_000:
                issues.append({
                    "field": "amount",
                    "issue": "Amount unusually high (possible anomaly)"
                })
        except:
            pass

    return {
        **state,
        "semantic_issues": issues
    }