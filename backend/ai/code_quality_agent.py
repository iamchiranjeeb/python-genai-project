import json
from langchain_core.messages import SystemMessage, HumanMessage
from .model import get_llm
from models import CodeReviewReport
from .prompts import get_code_quality_prompt
import time



def review_code_quality(code: str, language: str) -> CodeReviewReport:
    """Review source code for readability and maintainability."""

    if not code.strip():
        raise ValueError("Source code cannot be empty.")

    if not language.strip():
        raise ValueError("Programming language cannot be empty.")

    llm = get_llm()

    # Allow up to three attempts to call the LLM.
    max_retries = 4

    for attempt in range(max_retries):
        try:
            # Send the source code and analysis results to the LLM.
            response = llm.invoke(
                [
                    SystemMessage(content=get_code_quality_prompt()),
                    HumanMessage(
                        content=f"""
                        Programming language: {language}
        
                        Source code:
                        {code}
                        """
                    ),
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
                    "The Code Quality Detection Agent could not get a response "
                    "from the LLM after four attempts."
                ) from error

            # Wait two seconds before the next attempt.
            print("NVIDIA API Failed Code Quality Detection Report. Retrying....")
            time.sleep(60)

    if not isinstance(response.content, str) or not response.content.strip():
        raise ValueError("Code Quality Agent received an empty LLM response.")

    try:
        data = json.loads(response.content)
    except json.JSONDecodeError as error:
        print("Raw Code Quality Agent response:")
        print(repr(response.content))
        raise ValueError(
            "Code Quality Agent received invalid JSON."
        ) from error

    report = CodeReviewReport.model_validate(data)

    # Ensure this agent returns only code-quality findings.
    if any(finding.category != "quality" for finding in report.findings):
        raise ValueError(
            "Code Quality Agent returned a finding with an invalid category."
        )

    return report
