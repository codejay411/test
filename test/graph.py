from langgraph.graph import StateGraph
from typing import TypedDict

from agents import (
    validation_agent,
    semantic_agent,
    rca_agent,
    drift_agent,
    monitoring_agent
)


class ContractState(TypedDict):
    input_data: dict
    contract: dict
    status: str
    errors: list
    semantic_issues: list
    rca: str
    drift_detected: bool
    new_fields: list


def route(state):
    return "monitor" if state["status"] == "PASS" else "rca"


def build_graph():
    builder = StateGraph(ContractState)

    builder.add_node("validate", validation_agent)
    builder.add_node("semantic", semantic_agent)
    builder.add_node("rca", rca_agent)
    builder.add_node("drift", drift_agent)
    builder.add_node("monitor", monitoring_agent)

    builder.set_entry_point("validate")

    builder.add_edge("validate", "semantic")

    builder.add_conditional_edges(
        "semantic",
        route,
        {
            "monitor": "monitor",
            "rca": "rca"
        }
    )

    builder.add_edge("rca", "drift")
    builder.add_edge("drift", "monitor")

    builder.set_finish_point("monitor")

    return builder.compile()