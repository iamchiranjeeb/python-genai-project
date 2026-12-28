
import json
import time
from analysis import analyze_security
from .model import get_llm
from .prompts import get_bug_detection_prompt
from models import CodeReviewReport
from langchain_core.messages import SystemMessage, HumanMessage


def security_review(code: str, language: str) -> CodeReviewReport:
    """Review source code for security vulnerabilities."""

    if not code.strip():
        raise ValueError("Source code cannot be empty.")

    language = language.strip().lower()

    # Run Bandit for Python code.
    if language == "python":
        security_result = analyze_security(code)
    else:
        security_result = None

    # Prepare the scanner output for the LLM.
    security_json = json.dumps(security_result, indent=2)

    prompt = f"""
    Review this {language} code specifically for security vulnerabilities.

    Use the scanner results as supporting evidence, but verify every
    potential issue against the source code.
    Do not invent vulnerabilities.

    Security scanner results:
    {security_json}

    Source code:
    {code}
    """

    llm = get_llm()

    # Allow up to three attempts to call the LLM.
    max_retries = 4

    for attempt in range(max_retries):
        try:
            # Send the source code and analysis results to the LLM.
            result = llm.invoke(
                [
                    SystemMessage(
                        content=(
                            "You are a senior application security reviewer. "
                            "Analyze the supplied source code for security vulnerabilities only. "
                            "Use the scanner results as supporting evidence. "
                            "Return only a valid JSON object, with no Markdown fences "
                            "or additional text. Follow this exact structure: "
                            '{"summary":"Short security review summary","findings":['
                            '{"category":"security","severity":"high","title":"Issue title",'
                            '"description":"Explanation","line_number":1,'
                            '"suggested_fix":"Recommended fix"}]} '
                            "Allowed severities are critical, high, medium, low, and info. "
                            "If no security issues are found, return an empty findings array."
                        )
                    ),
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
                    "The Bug Detection Agent could not get a response "
                    "from the LLM after three attempts."
                ) from error

            # Wait two seconds before the next attempt.
            print("NVIDIA API Failed in Security Agent Report. Retrying....")
            time.sleep(60)

    if not result.content or not result.content.strip():
        raise ValueError("Security Agent received an empty LLM response.")

    try:
        data = json.loads(result.content)
    except json.JSONDecodeError as error:
        print("\n===== RAW SECURITY AGENT RESPONSE =====")
        print(repr(result.content))

        print("\n===== JSON ERROR LOCATION =====")
        print(f"Line: {error.lineno}, Column: {error.colno}")
        print(f"Error: {error.msg}")

        raise ValueError(
            "Security Agent received invalid JSON."
        ) from error

    report = CodeReviewReport.model_validate(data)

    # Keep only security findings in this agent's report.
    report.findings = [
        finding
        for finding in report.findings
        if finding.category == "security"
    ]

    return report
