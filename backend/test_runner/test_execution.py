from pathlib import Path
from .runner import run_tests


"""
    small helper function that saves the AI-generated tests and original source code before Docker executes them.
"""

def save_and_run_tests(
    code: str,
    filename: str,
    test_report,
) -> dict:
    # 1. Create a workspace for the generated files.
    project_root = Path(__file__).resolve().parents[2]

    workspace = (
        project_root
        / "backend"
        / "test_runner"
        / "generated_tests"
    )

    workspace.mkdir(parents=True, exist_ok=True)

    # 2. Save the original source code.
    source_file = workspace / Path(filename).name

    source_file.write_text(
        code,
        encoding="utf-8",
    )

    # 3. Collect generated test code.
    test_code_parts = []

    for test_case in test_report.test_cases:
        current_test_code = test_case.test_code
        current_test_code = current_test_code.replace("\\n", "\n")
        test_code_parts.append(current_test_code)

    # 4. Save all generated tests in one file.
    test_file = workspace / f"test_{source_file.stem}.py"

    test_code = "\n\n".join(test_code_parts)

    test_file.write_text(
        test_code + "\n",
        encoding="utf-8",
    )

    # 5. Execute the tests inside Docker.
    results = run_tests(
        test_directory=workspace,
        source_directory=workspace,
    )

    return results
