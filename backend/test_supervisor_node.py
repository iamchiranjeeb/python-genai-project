
from graphs import build_supervisor_graph
from textwrap import dedent


def test_supervisor_graph():
    graph = build_supervisor_graph()


    initial_state = {
        "code": dedent("""
            def run_code(a, b, user_input):
                result = a / b
                temp = a * b
                duplicate = a * b
                return eval(user_input) + result + temp + duplicate
        """).strip(),
        "language": "python",
        "review_request": (
            "Perform a complete code review. "
            "Select and execute all four specialist agents."
        ),
        "errors": [],
    }

    print("\n===== RUNNING SUPERVISOR GRAPH =====")

    result = graph.invoke(initial_state)

    print("\n===== SUPERVISOR DECISION =====")
    print("Selected agents:", result.get("selected_agents"))
    print("Completed agents:", result.get("completed_agents"))
    print("Pending agents:", result.get("pending_agents"))

    print("\n===== AGENT RESULTS =====")
    print("Bug report:", result.get("bug_report"))
    print("Security report:", result.get("security_report"))
    print("Quality report:", result.get("quality_report"))
    print("Test report:", result.get("test_report"))

    print("\n===== FINAL REVIEW REPORT =====")
    final_report = result.get("final_report")

    if final_report is not None:
        print(final_report.model_dump_json(indent=2))
    else:
        print("No final report was produced.")

    print("\n===== ERRORS =====")
    for error in result.get("errors", []):
        print("-", error)

    # Verify that the graph completed its workflow.
    assert final_report is not None, "Final report was not produced."
    assert result.get("pending_agents") == [], (
        "Some selected agents remain pending."
    )

    # Verify that all four agents were selected for this full review.
    expected_agents = {
        "bug_detection",
        "security_review",
        "code_quality",
        "test_generation",
    }

    assert set(result.get("selected_agents", [])) == expected_agents, (
        "The Supervisor did not select all four specialist agents."
    )

    assert result.get("bug_report") is not None
    assert result.get("security_report") is not None
    assert result.get("quality_report") is not None
    assert result.get("test_report") is not None

    assert not result.get("errors", []), (
        f"One or more agents failed: {result['errors']}"
    )

    assert len(result["test_report"].test_cases) > 0

    # A failed specialist is recorded as an error, so completion alone
    # does not guarantee every specialist returned a report.
    print("\nSupervisor Graph workflow completed!")


if __name__ == "__main__":
    test_supervisor_graph()
