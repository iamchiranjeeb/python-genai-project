from langgraph.graph import StateGraph, START, END
from models import CodeReviewReport
from .state import SupervisorState
from .supervisor_nodes import supervisor_decision_node
from ai import (
    review_code_with_analysis,
    security_review,
    review_code_quality,
    generate_test_cases
)
from test_runner import (
    run_tests,
    save_and_run_tests
)

def run_next_agent_node(state: SupervisorState) -> dict:
    """Execute the next selected agent and store its result."""

    pending_agents = state.get("pending_agents", [])

    if not pending_agents:
        return {}

    # Take the next agent from the pending list.
    agent = pending_agents[0]

    # Update progress, even if this agent subsequently fails.
    updates = {
        "pending_agents": pending_agents[1:],
        "completed_agents": state.get("completed_agents", []) + [agent],
    }

    try:
        code = state["code"]
        language = state["language"]

        if agent == "bug_detection":
            updates["bug_report"] = review_code_with_analysis(
                code=code,
                language=language,
            )

        elif agent == "security_review":
            updates["security_report"] = security_review(
                code=code,
                language=language,
            )

        elif agent == "code_quality":
            updates["quality_report"] = review_code_quality(
                code=code,
                language=language,
            )

        elif agent == "test_generation":
            
            filename = state.get("filename", "unknown.py")

            # 1. Generate test cases using the AI.
            test_report = generate_test_cases(
                code=code,
                language=language,
                filename=filename,
            )

            # 2. Save the tests and execute them using Docker.
            execution_results = save_and_run_tests(
                code=code,
                filename=filename,
                test_report=test_report,
            )

            # 3. Store both generated tests and execution results.
            updates["test_report"] = test_report
            updates["test_execution_results"] = execution_results

        else:
            raise ValueError(f"Unknown agent: {agent}")

    except Exception as error:
        errors = state.get("errors", [])
        updates["errors"] = errors + [
            f"{agent} failed: {error}"
        ]

    return updates


def route_after_agent(state: SupervisorState) -> str:
    """Decide whether to execute another agent or aggregate results."""

    if state.get("pending_agents"):
        return "run_next_agent"

    return "aggregate_reports"



def aggregate_supervisor_reports_node(state: SupervisorState) -> dict:
    """Combine findings and summarize only the requested checks."""

    findings = []
    summary_parts = []
    selected_agents = set(state.get("selected_agents", []))

    reports = {
        "bug_detection": ("bug_report", "bug"),
        "security_review": ("security_report", "security"),
        "code_quality": ("quality_report", "quality"),
    }

    for agent_name, (report_name, category) in reports.items():
        if agent_name not in selected_agents:
            continue

        report = state.get(report_name)

        if report is None:
            summary_parts.append(f"{agent_name} failed")
            continue

        findings.extend(report.findings)

        count = sum(
            finding.category == category
            for finding in report.findings
        )

        summary_parts.append(
            f"{agent_name}: {count} finding(s)"
        )

    
    if "test_generation" in selected_agents:
        test_report = state.get("test_report")
        execution_results = state.get("test_execution_results")

        if test_report is None:
            summary_parts.append("test_generation failed")
        else:
            summary_parts.append(
                f"test_generation: "
                f"{len(test_report.test_cases)} test case(s) generated"
            )

        if execution_results is not None:
            if execution_results.get("passed"):
                summary_parts.append("test_execution: passed")
            else:
                summary_parts.append("test_execution: failed")


    if not summary_parts:
        summary_parts.append("No review checks were completed.")

    final_report = CodeReviewReport(
        summary="; ".join(summary_parts),
        findings=findings,
    )

    return {"final_report": final_report}



def build_supervisor_graph():
    """Build and compile the Supervisor workflow."""

    graph = StateGraph(SupervisorState)

    graph.add_node("supervisor_decision", supervisor_decision_node)
    graph.add_node("run_next_agent", run_next_agent_node)
    graph.add_node(
        "aggregate_reports",
        aggregate_supervisor_reports_node,
    )

    graph.add_edge(START, "supervisor_decision")
    graph.add_edge("supervisor_decision", "run_next_agent")

    graph.add_conditional_edges(
        "run_next_agent",
        route_after_agent,
        {
            "run_next_agent": "run_next_agent",
            "aggregate_reports": "aggregate_reports",
        },
    )

    graph.add_edge("aggregate_reports", END)

    return graph.compile()
