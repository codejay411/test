from llm.llm_model import call_llm
import json


def rca_agent(state):
    errors = state.get("errors")
    input_data = state.get("input_data")

    # 🔥 Reduce token size (important)
    small_input = dict(list(input_data.items())[:5]) if input_data else {}

    prompt = f"""
    You are a senior data quality engineer.

    TASK:
    Perform Root Cause Analysis (RCA) for the given validation error.

    RULES:
    - Explain WHY the error occurred
    - Identify WHICH field caused the issue
    - Be precise and technical
    - Keep answer short (3–4 lines max)
    - Do NOT hallucinate

    ------------------------
    INPUT DATA:
    {json.dumps(small_input, indent=2)}

    VALIDATION ERROR:
    {errors}
    ------------------------

    OUTPUT FORMAT:
    - Problem:
    - Cause:
    - Impact:
    """

    rca = call_llm(prompt)

    return {
        **state,
        "rca": rca
    }