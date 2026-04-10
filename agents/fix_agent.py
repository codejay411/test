from llm.llm_model import call_llm
from services.vector_store import retrieve_memory

def fix_agent(state):
    past = retrieve_memory(state["rca"])

    prompt = f"""
    Issue: {state['rca']}
    Past fixes: {past}

    Suggest exact fix.
    """

    return {**state, "suggestions": call_llm(prompt)}