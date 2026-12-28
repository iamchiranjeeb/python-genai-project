from models import CodeReviewReport,ReviewFinding
from .model import get_strctured_llm,get_llm
import json
import time
from langchain_core.messages import SystemMessage, HumanMessage
from .prompts import get_code_review_prompt,get_bug_detection_prompt2
from analysis import analyze_code,analyze_security

sys_prompt = get_code_review_prompt()
bug_prompt = get_bug_detection_prompt2()

def review_code(code: str) -> CodeReviewReport:
    """Review Python code and return a structured report."""

    if not code.strip():
        raise ValueError("Code cannot be empty.")

    llm = get_llm()
    prompt = f"Review this Python code for bugs:\n{code}"

    messages = [
        SystemMessage(content=sys_prompt),
        HumanMessage(content=prompt)
    ]

    result = llm.invoke(messages)

    if result.content != "":
        data = json.loads(result.content)
        report = CodeReviewReport.model_validate(data)
        return report
    else:
        raise ValueError("LLM Returned an Empty Content.")


def review_code_with_analysis(code: str, language: str) -> CodeReviewReport:
    """Review code using static-analysis results and the LLM."""

    #Reject Empty Source Code
    if not code.strip():
        raise ValueError("Source Code Can`t be empty")

    language = language.strip().lower()

    # Run the appropriate analyzer for the specified language.
    analysis_result = analyze_code(code, language)

    # Convert the Pydantic analysis result into a JSON string.
    analysis_json = analysis_result.model_dump_json(indent=2)

    if not analysis_result.syntax_valid:

        # Create a finding using the detected syntax error.
        finding = ReviewFinding(
            category="bug",
            severity="high",
            title="Syntax error detected",
            description=analysis_result.error or "Invalid source-code syntax.",
            line_number=analysis_result.line_number,
            suggested_fix="Correct the syntax error and analyze the code again.",
        )

        # Return a structured report without calling the LLM.
        return CodeReviewReport(
            summary="Static analysis detected a syntax error.",
            findings=[finding],
        )

    # Create the prompt containing both the source code and analysis results.
    
    prompt = f"""
        Review the following {language} code specifically for bugs and runtime errors.

        Focus on:
        1. Logic errors and incorrect calculations.
        2. Runtime exceptions and failure scenarios.
        3. Incorrect conditions, loops, and control flow.
        4. Boundary cases and edge cases.
        5. Missing-value handling and invalid input.
        6. Incorrect assumptions about data types or function outputs.

        Use the static-analysis results as supporting information.
        Verify potential issues against the source code.
        Do not invent bugs or report speculative issues as confirmed defects.
        Avoid duplicate findings.

        Static-analysis results:
        {analysis_json}

        Source code:
        {code}
    """

    # Get the configured NVIDIA language model.
    llm = get_llm()

    # Send the prompt to the model and receive its response.
    # Send the source code and analysis results to the LLM.

    # Allow up to three attempts to call the LLM.
    max_retries = 4

    for attempt in range(max_retries):
        try:
            # Send the source code and analysis results to the LLM.
            result = llm.invoke(
                [
                    SystemMessage(content=bug_prompt),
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
            print("NVIDIA API Failed in Bug Detection Report. Retrying....")
            time.sleep(60)


    # Check whether the LLM returned any content.
    if not result.content or not result.content.strip():
        raise ValueError("LLM Returned an Empty Content.")

    try:
        data  = json.loads(result.content)
    except json.JSONDecodeError as e:
        print("\n===== RAW LLM RESPONSE =====")
        print(repr(result.content))
        raise ValueError(
            "LLM returned invalid JSON."
        ) from e

    # Validate the dictionary against the CodeReviewReport model.
    # Validate the LLM response against our Pydantic schema.
    try:
        report = CodeReviewReport.model_validate(data)

    # Handle missing fields or invalid field values.
    except Exception as error:
        raise ValueError(
            "LLM response does not match the CodeReviewReport schema."
        ) from error

    return report