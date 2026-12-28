import json,time
from langchain_core.messages import SystemMessage, HumanMessage
from ai import get_llm
from .state import SupervisorState


AVAILABLE_AGENTS = {
    "bug_detection",
    "security_review",
    "code_quality",
    "test_generation",
}


def supervisor_decision_node(state: SupervisorState) -> dict:
    """Choose which specialist agents should review the submitted code."""

    
    # If the caller explicitly selects agents, use that selection.
    requested_agents = state.get("selected_agents")

    if requested_agents is not None:
        if not isinstance(requested_agents, list) or not requested_agents:
            raise ValueError(
                "selected_agents must be a non-empty list."
            )

        if not all(
            isinstance(agent, str) and agent in AVAILABLE_AGENTS
            for agent in requested_agents
        ):
            raise ValueError(
                "selected_agents contains an unknown agent."
            )

        # Remove duplicates while preserving order.
        selected_agents = list(dict.fromkeys(requested_agents))

        return {
            "selected_agents": selected_agents,
            "pending_agents": selected_agents.copy(),
            "completed_agents": [],
            "errors": state.get("errors", []),
        }


    review_request = state.get(
        "review_request",
        "Perform a complete code review.",
    )

    prompt = f"""
    You are the supervisor of a multi-agent code review system.

    Choose the specialist agents needed to satisfy the user's request.

    Available agents:
    - bug_detection: finds logic errors and runtime bugs.
    - security_review: finds security vulnerabilities.
    - code_quality: checks readability, duplication, complexity,
    and maintainability.
    - test_generation: generates test cases.

    Rules:
    - Select only agents relevant to the user's request.
    - If the user requests a complete or general code review,
    select all four agents.
    - If the request is unclear, select all four agents.
    - Use only the exact agent names listed above.
    - Do not analyze the code yourself. Only select agents.
    - Return only valid JSON, with no Markdown or extra text.

    Required JSON format:
    {{
        "selected_agents": [
            "bug_detection",
            "security_review"
        ]
    }}

    User request:
    {review_request}

    Programming language:
    {state["language"]}

    Source code:
    {state["code"]}
    """

    try:
        llm = get_llm()

        # Allow up to three attempts to call the LLM.
        max_retries = 4
        
        for attempt in range(max_retries):
            try:
                # Send the source code and analysis results to the LLM.
                response = llm.invoke(
                    [
                        SystemMessage(content="Select the appropriate agents and return valid JSON only."),
                        HumanMessage(content=prompt),
                    ],
                    max_tokens=32768,
                    reasoning_budget=4096,
                )

                # Stop retrying after a successful response.
                break

            except Exception as error:
                # Raise an error if all attempts have failed.
                if attempt == max_retries - 1:
                    raise RuntimeError(
                        "The Super Visor Node Could not Get a Response "
                        "from the LLM after Four attempts."
                    ) from error

                # Wait two seconds before the next attempt.
                print("NVIDIA API Failed in Super Visor Node Agent. Retrying....")
                time.sleep(60)

        if not isinstance(response.content, str) or not response.content.strip():
            raise ValueError("Supervisor received an empty LLM response.")

        data = json.loads(response.content)
        selected_agents = data.get("selected_agents")

        if not isinstance(selected_agents, list):
            raise ValueError("selected_agents must be a list.")

        if not all(
            isinstance(agent, str) and agent in AVAILABLE_AGENTS
            for agent in selected_agents
        ):
            raise ValueError("Supervisor returned an unknown agent name.")

        # Remove duplicates while preserving order.
        selected_agents = list(dict.fromkeys(selected_agents))

        if not selected_agents:
            raise ValueError("Supervisor did not select any agents.")

        errors = state.get("errors", [])

    except Exception as error:
        # If planning fails, run a complete review rather than
        # silently skipping specialist agents.
        selected_agents = sorted(AVAILABLE_AGENTS)
        errors = state.get("errors", []) + [
            f"Supervisor decision failed; using all agents: {error}"
        ]

    return {
        "selected_agents": selected_agents,
        "pending_agents": selected_agents.copy(),
        "completed_agents": [],
        "errors": errors,
    }
