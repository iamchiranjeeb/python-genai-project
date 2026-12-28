from langgraph.graph import StateGraph, START, MessagesState
from langgraph.prebuilt import ToolNode, tools_condition
from ai import get_react_agent_model,detect_code_bugs,scan_code_security,generate_code_tests,check_code_quality

def build_react_graph():
    # 1. Initialize the graph
    graph = StateGraph(MessagesState)

    # 2. Define the agent node
    def agent_node(state: MessagesState):
        llm = get_react_agent_model()

        response = llm.invoke(state["messages"])

        return {"messages": [response]}

    # 3. Register the agent node
    graph.add_node("agent", agent_node)

    # 4. Create the ToolNode
    tool_node = ToolNode([detect_code_bugs,scan_code_security,generate_code_tests,check_code_quality])

    # 5. Register the ToolNode
    graph.add_node("tools", tool_node)

    # 6. Connect the starting point to the agent
    graph.add_edge(START, "agent")

    # 7. Route based on the agent's response
    graph.add_conditional_edges(
        "agent",
        tools_condition,
    )

    # 8. Return tool results to the agent
    graph.add_edge("tools", "agent")

    # 9. Compile the graph
    react_graph = graph.compile()

    return react_graph