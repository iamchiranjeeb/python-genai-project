from langgraph.graph import StateGraph, START, END
from .state import ReviewState
from .nodes import (
    bug_detection_node,
    security_agent_node,
    aggregate_reports_node
)


def build_review_graph():
    graph = StateGraph(ReviewState)

    # Register both agent nodes.
    graph.add_node("bug_detection", bug_detection_node)
    graph.add_node("security_review", security_agent_node)
    graph.add_node("aggregate_reports", aggregate_reports_node)

    # Run bug detection first, then security review.
    graph.add_edge(START, "bug_detection")
    graph.add_edge("bug_detection", "security_review")
    graph.add_edge("security_review", "aggregate_reports")
    graph.add_edge("aggregate_reports", END)

    return graph.compile()
