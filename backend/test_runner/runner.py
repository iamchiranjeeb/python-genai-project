import subprocess
from pathlib import Path

def check_docker():
    result = subprocess.run(
        ["docker", "--version"],
        capture_output=True,
        text=True,
        timeout=10,
    )

    return {
        "available": result.returncode == 0,
        "output": result.stdout.strip() or result.stderr.strip(),
    }


# def run_tests():
#     project_root = Path(__file__).resolve().parents[2]
#     test_directory = project_root / "backend" / "test_runner" / "sample_tests"

#     command = [
#         "docker",
#         "run",
#         "--rm",
#         "-v",
#         f"{test_directory}:/workspace",
#         "code-review-test-runner",
#     ]

#     result = subprocess.run(
#         command,
#         capture_output=True,
#         text=True,
#         timeout=60,
#     )

#     return {
#         "passed": result.returncode == 0,
#         "output": result.stdout.strip(),
#         "errors": result.stderr.strip(),
#     }


"""
    test_directory = Where the generated test files are stored
    source_directory = Where the source code being tested is stored
"""

r"""
Sample Docker Command

docker run --rm -v C:\Users\chand\OneDrive\Desktop\Test-Proj\backend\test_runner\generated_tests:/workspace/tests:ro -v C:\Users\chand\OneDrive\Desktop\Test-Proj\backend\test_runner\generated_tests:/workspace/source:ro -e PYTHONPATH=/workspace/source code-review-test-runner pytest -q --tb=short -p no:cacheprovider /workspace/tests --import-mode=prepend
"""

def run_tests(test_directory=None, source_directory=None):
    project_root = Path(__file__).resolve().parents[2]

    if test_directory is None:
        test_directory = (
            project_root / "backend" / "test_runner" / "sample_tests"
        )

    test_directory = Path(test_directory).resolve()

    if not test_directory.is_dir():
        return {
            "passed": False,
            "output": "",
            "errors": f"Test directory not found: {test_directory}",
        }

    if source_directory is not None:
        source_directory = Path(source_directory).resolve()

        if not source_directory.is_dir():
            return {
                "passed": False,
                "output": "",
                "errors": f"Source directory not found: {source_directory}",
            }

    command = [
        "docker",
        "run",
        "--rm",
        "-v",
        f"{test_directory}:/workspace/tests:ro",
    ]

    if source_directory is not None:
        command.extend([
            "-v",
            f"{source_directory}:/workspace/source:ro",
            "-e",
            "PYTHONPATH=/workspace/source",
        ])

    command.extend([
        "code-review-test-runner",
        "pytest",
        "-q",
        "--tb=short",
        "-p",
        "no:cacheprovider",
        "/workspace/tests",
    ])

    if source_directory is not None:
        command.extend(["--import-mode=prepend"])

    try:

        command_string = " ".join(command)
        print(f"Command : {command_string}")

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=60,
        )

        return {
            "passed": result.returncode == 0,
            "output": result.stdout.strip(),
            "errors": result.stderr.strip(),
        }

    except subprocess.TimeoutExpired:
        return {
            "passed": False,
            "output": "",
            "errors": "Test execution timed out after 60 seconds.",
        }



if __name__ == "__main__":
    custom_dir = (
        Path(__file__).resolve().parent
        / "generated_tests"
    )
    # print("Docker:", check_docker())


    # custom_dir = Path(__file__).resolve().parent / "sample_tests"
    
    source_dir = custom_dir

    test_results = run_tests(
        test_directory=custom_dir,
        source_directory=source_dir,
    )

    print("TEST RESULTS ...")
    print(test_results)
