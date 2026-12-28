from ai import review_code_with_analysis,security_review
from .state import ReviewState
from models import CodeReviewReport


def bug_detection_node(state: ReviewState) -> dict:
    """Run bug detection and record any failure."""
    try:
        report = review_code_with_analysis(
            code=state["code"],
            language=state["language"],
        )
        return {"bug_report": report}

    except Exception as error:
        message = f"Bug Detection Agent failed: {error}"
        return {
            "bug_report": None,
            "errors": state.get("errors", []) + [message],
        }


def security_agent_node(state: ReviewState) -> dict:
    """Run security review and record any failure."""
    try:
        report = security_review(
            code=state["code"],
            language=state["language"],
        )
        return {"security_report": report}

    except Exception as error:
        message = f"Security Agent failed: {error}"
        return {
            "security_report": None,
            "errors": state.get("errors", []) + [message],
        }


def aggregate_reports_node(state: ReviewState) -> dict:
    """Combine successful reports into one final report."""
    bug_report = state.get("bug_report")
    security_report = state.get("security_report")

    findings = []

    if bug_report is not None:
        findings.extend(bug_report.findings)

    if security_report is not None:
        findings.extend(security_report.findings)

    bug_count = sum(1 for finding in findings if finding.category == "bug")
    security_count = sum(
        1 for finding in findings if finding.category == "security"
    )

    final_report = CodeReviewReport(
        summary=(
            f"Combined review completed with {len(findings)} findings: "
            f"{bug_count} bugs and {security_count} security issues."
        ),
        findings=findings,
    )

    return {"final_report": final_report}
