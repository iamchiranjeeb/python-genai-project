import json
import time
from langchain_core.messages import SystemMessage, HumanMessage
from .model import get_llm
from .prompts import get_test_generation_prompt_new
from models import TestGenerationResult

def generate_test_cases(code: str, language: str, filename: str) -> dict:
    """
    Generate only 5 test cases:
    - 2 normal cases
    - 1 boundary case
    - 1 invalid input case
    - 1 edge case

    Keep each test case's explanation concise.
    Return only valid JSON. Do not include Markdown fences.
    """

    if not code.strip():
        raise ValueError("Source code cannot be empty.")

    language = language.strip().lower()

    
    
    prompt = f"""
        Generate Python test cases for the supplied source code.

        Programming language: {language}
        Source filename: {filename}

        RULES:

        1. Analyze the supplied source code before generating tests.
        2. Generate tests only for functions, classes, and behavior supported by the source code.
        3. Do not invent functions, modules, imports, APIs, databases, Django functionality,
        AWS SQS functionality, or other external services.
        4. Do not assume the project uses Django or any other framework without evidence.
        5. Use pytest for Python tests.
        6. Use the filename to determine the import path only when the available
        information supports that path. Never invent an import path.
        7. Generate up to 5 meaningful automated test cases:
        - 2 normal cases, when applicable
        - 1 boundary case, when applicable
        - 1 invalid-input case, when applicable
        - 1 edge case, when applicable
        8. Do not duplicate test cases just to reach five.
        9. If a test requires unavailable context or cannot be tested reliably,
        do not invent an automated test. Mark that functionality for manual testing.
        10. For a manual-only test case:
            - Set test_code to an empty string.
            - Set expected_result to exactly:
            "This needs to be tested manually."
            - Explain why in the reason field.
        11. If no meaningful automated tests can be generated, return an empty
            test_cases list and explain the limitation in summary.
        12. Generate automated tests for testable functionality even when other
            functionality requires manual testing.
        13. Do not claim tests have passed unless they have actually been executed.

        Return valid JSON only, without Markdown fences.

        The JSON must match the TestGenerationResult schema:
        - summary: string
        - test_cases: list of objects containing:
        name, input, expected_result, reason, test_code

        Source code:
        {code}
    """



    llm = get_llm()
    max_retries = 4

    for attempt in range(max_retries):
        try:
            result = llm.invoke(
                [
                    SystemMessage(content=get_test_generation_prompt_new()),
                    HumanMessage(content=prompt),
                ],
                max_tokens=32768,
                reasoning_budget=4096,
            )
            break

        except Exception as error:
            if attempt == max_retries - 1:
                raise RuntimeError(
                    "Test Generation Agent could not get a response "
                    "from the LLM after three attempts."
                ) from error

            print("Test Generation Agent request failed. Retrying...")
            time.sleep(60)

    if not result.content or not result.content.strip():
        print("LLM response metadata:", result.response_metadata)
        print("LLM additional info:", result.additional_kwargs)
        raise ValueError(
            "Test Generation Agent received an empty LLM response. "
            "The model may have stopped before generating its answer."
        )    

    try:
        data = json.loads(result.content)
    except json.JSONDecodeError as error:
        print("\n===== RAW LLM RESPONSE =====")
        print(repr(result.content))
        print("\n===== JSON ERROR LOCATION =====")
        print(f"Line: {error.lineno}, Column: {error.colno}")
        print(f"Error: {error.msg}")

        raise ValueError(
            "Test Generation Agent received invalid JSON."
        ) from error

    
    if not isinstance(data, dict) or not isinstance(data.get("test_cases"), list):
        raise ValueError("Test Generation Agent returned an invalid response structure.")

    # Convert numeric expected results into strings before validation.
    for test_case in data["test_cases"]:
        if not isinstance(test_case, dict):
            continue

        expected_result = test_case.get("expected_result")

        if isinstance(expected_result, (int, float)):
            test_case["expected_result"] = str(expected_result)

    # Normalize test cases before Pydantic validation.
    for index, test_case in enumerate(data["test_cases"], start=1):
        if not isinstance(test_case, dict):
            raise ValueError(
                f"Test case {index} must be a JSON object."
            )

        # Some LLM responses may use "description" instead of "reason".
        if "reason" not in test_case:
            if isinstance(test_case.get("description"), str):
                test_case["reason"] = test_case["description"]
            else:
                test_name = test_case.get(
                    "name",
                    f"Test case {index}",
                )
                test_case["reason"] = (
                    f"Tests the expected behavior of {test_name}."
                )

    return TestGenerationResult.model_validate(data)

