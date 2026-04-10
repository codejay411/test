from llm.llm_model import call_llm

def drift_agent(state):
    prompt = f"""
    Contract: {state['contract']}
    Data: {state['input_data']}

    Detect schema drift and impact.
    """

    return {**state, "drift": call_llm(prompt)}