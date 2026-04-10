from langgraph.graph import StateGraph
from core.state import ContractState

from agents.validation_agent import validation_agent
from agents.semantic_agent import semantic_agent
from agents.rca_agent import rca_agent
from agents.fix_agent import fix_agent
from agents.drift_agent import drift_agent
from agents.learning_agent import learning_agent

def route(state):
    return "rca" if state["status"] == "FAIL" else "__end__"

def build_graph():
    builder = StateGraph(ContractState)

    builder.add_node("validate", validation_agent)
    builder.add_node("semantic", semantic_agent)
    builder.add_node("rca", rca_agent)
    builder.add_node("fix", fix_agent)
    builder.add_node("learn", learning_agent)
    builder.add_node("drift", drift_agent)

    builder.set_entry_point("validate")

    builder.add_edge("validate", "semantic")

    builder.add_conditional_edges("semantic", route, {
        "rca": "rca",
        "__end__": "__end__"
    })

    builder.add_edge("rca", "fix")
    builder.add_edge("fix", "learn")
    builder.add_edge("learn", "drift")
    builder.add_edge("drift", "__end__")

    return builder.compile()