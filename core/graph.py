from langgraph.graph import StateGraph

from agents.validation_agent import validation_agent
from agents.semantic_agent import semantic_agent
from agents.drift_agent import drift_agent
from agents.rca_agent import rca_agent
from agents.fix_agent import fix_agent


# 🔥 Decision function (core logic)
def decide_next(state):
    """
    Decide whether to continue to RCA or end
    """

    # Merge semantic issues into errors
    semantic_issues = state.get("semantic_issues", [])
    errors = state.get("errors", [])

    if semantic_issues:
        errors.extend([issue["issue"] for issue in semantic_issues])

    state["errors"] = errors

    # If any error exists → FAIL
    if errors:
        state["status"] = "FAIL"
        return "rca"

    return "end"


def build_graph():
    builder = StateGraph(dict)

    # 🔹 Nodes
    builder.add_node("validation", validation_agent)
    builder.add_node("semantic", semantic_agent)
    builder.add_node("drift", drift_agent)
    builder.add_node("rca", rca_agent)
    builder.add_node("fix", fix_agent)

    # 🔹 Entry
    builder.set_entry_point("validation")

    # 🔹 Flow
    builder.add_edge("validation", "semantic")

    builder.add_conditional_edges(
        "semantic",
        decide_next,
        {
            "rca": "rca",
            "end": "__end__"
        }
    )

    # 🔹 Failure flow
    builder.add_edge("rca", "fix")
    builder.add_edge("fix", "drift")
    builder.add_edge("drift", "__end__")

    return builder.compile()