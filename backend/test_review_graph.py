
from langchain_core.messages import HumanMessage
from graphs import build_react_graph


def test_react_graph_runs_all_agents():
    graph = build_react_graph()

    code = """
    def run_code(a, b, user_input):
        result = a / b
        temp = a * b
        duplicate = a * b
        return eval(user_input) + result + temp + duplicate
    """

    prompt = f"""
    Perform a complete code review of this Python code.

    You MUST use all four available tools:
    1. detect_code_bugs
    2. scan_code_security
    3. generate_code_tests
    4. check_code_quality

    Use each tool at least once before producing your final response.
    Combine the results into a clear report covering bugs, security,
    code quality, and generated test cases.

    Source code:
    {code}
    """

    print("\n===== RUNNING REACT CODE REVIEW =====")

    result = graph.invoke({
        "messages": [HumanMessage(content=prompt)]
    })

    # Find which tools the agent actually called.
    called_tools = []

    for message in result["messages"]:
        for tool_call in getattr(message, "tool_calls", []):
            called_tools.append(tool_call["name"])

    print("\n===== TOOLS CALLED =====")
    for tool_name in called_tools:
        print(f"- {tool_name}")

    print("\n===== FINAL REVIEW REPORT =====")
    print(result["messages"][-1].content)

    required_tools = {
        "detect_code_bugs",
        "scan_code_security",
        "generate_code_tests",
        "check_code_quality",
    }

    missing_tools = required_tools - set(called_tools)

    assert not missing_tools, (
        f"The ReAct agent did not call these tools: {missing_tools}"
    )

    print("\nSUCCESS: All four tools were invoked!")


if __name__ == "__main__":
    test_react_graph_runs_all_agents()
