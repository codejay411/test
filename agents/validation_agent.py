from services.validator import validate_data

def validation_agent(state):
    result = validate_data(state["input_data"], state["contract"])
    return {**state, **result}