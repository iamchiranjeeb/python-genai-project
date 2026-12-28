from typing import TypedDict
from models import CodeReviewReport,TestGenerationResult
from typing import TypedDict, NotRequired


class ReviewState(TypedDict):
    code: str
    language: str
    bug_report: CodeReviewReport | None
    security_report: CodeReviewReport | None
    final_report: None
    errors: list[str]


class SupervisorState(TypedDict):
    # Input supplied by the user
    code: str
    language: str
    filename: NotRequired[str]

    # Supervisor's plan and progress
    selected_agents: NotRequired[list[str]]
    pending_agents: NotRequired[list[str]]
    completed_agents: NotRequired[list[str]]
    review_request: NotRequired[str]

    # Results from specialist agents
    bug_report: NotRequired[CodeReviewReport | None]
    security_report: NotRequired[CodeReviewReport | None]
    quality_report: NotRequired[CodeReviewReport | None]
    test_report: NotRequired[TestGenerationResult | None]
    test_execution_results: NotRequired[dict]

    # Final output and error tracking
    final_report: NotRequired[CodeReviewReport | None]
    errors: NotRequired[list[str]]
