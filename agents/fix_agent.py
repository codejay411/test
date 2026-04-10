from llm.llm_model import call_llm
import json


def fix_agent(state):
    errors = state.get("errors")
    rca = state.get("rca")
    input_data = state.get("input_data")

    # 🔥 Reduce input size (avoid token issues)
    small_input = dict(list(input_data.items())[:5]) if input_data else {}

    prompt = f"""
    You are a data quality expert.

    TASK:
    Suggest a precise fix for the given data issue.

    RULES:
    - Be specific and actionable
    - If it's a data issue → suggest corrected value
    - If it's schema issue → suggest change
    - Keep response short (max 3 points)

    ------------------------
    INPUT DATA:
    {json.dumps(small_input, indent=2)}

    ERROR:
    {errors}

    ROOT CAUSE:
    {rca}
    ------------------------

    OUTPUT FORMAT:
    - Issue:
    - Fix:
    - Example (if possible):
    """

    suggestions = call_llm(prompt)

    return {
        **state,
        "suggestions": suggestions
    }