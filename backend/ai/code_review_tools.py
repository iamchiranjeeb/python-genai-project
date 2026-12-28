from langchain_core.tools import tool
from .bug_detection_agent import review_code_with_analysis
from .security_agent import security_review
from .test_generation_agent import generate_test_cases
from .code_quality_agent import review_code_quality

@tool
def detect_code_bugs(code: str, language: str) -> str:
    """Analyze source code for logic bugs, runtime errors, and edge cases."""

    report = review_code_with_analysis(
        code=code,
        language=language,
    )

    return report.model_dump_json(indent=2)

@tool
def scan_code_security(code: str, language: str) -> str:
    """Analyze source code for security vulnerabilities."""

    report = security_review(
        code=code,
        language=language,
    )

    return report.model_dump_json(indent=2)


@tool
def generate_code_tests(
    code: str,
    language: str,
    filename: str,
) -> str:
    """Generate executable test cases for the supplied source code."""

    report = generate_test_cases(
        code=code,
        language=language,
        filename=filename,
    )

    return report.model_dump_json(indent=2)


@tool
def check_code_quality(code: str, language: str) -> str:
    """Analyze source code for readability, duplication, complexity, and maintainability."""

    report = review_code_quality(code=code,language=language)

    return report
