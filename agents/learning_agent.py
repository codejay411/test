from services.vector_store import add_memory

def learning_agent(state):
    if state["status"] == "FAIL":
        add_memory(str(state))
    return state