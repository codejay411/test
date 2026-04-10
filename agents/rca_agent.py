from llm.llm_model import call_llm
from services.vector_store import retrieve_memory

def rca_agent(state):
    past = retrieve_memory(str(state["errors"]))

    prompt = f"""
    Current Error: {state['errors']}
    Past Similar Cases: {past}
    Data: {state['input_data']}

    Explain root cause deeply.
    """

    return {**state, "rca": call_llm(prompt)}