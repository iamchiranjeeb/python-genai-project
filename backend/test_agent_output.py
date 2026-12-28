
from pathlib import Path

from ai import generate_test_cases


# Step 1: Provide sample source code.

code = """
def add(a, b):
    return a + b
"""

filename = "calculator.py"

code = """
def process_payment(payment_gateway, payment_id):
    return payment_gateway.charge(payment_id)
"""

filename = "payment_service.py"


# Step 2: Generate test cases using the AI.
result = generate_test_cases(
    code=code,
    language="python",
    filename=filename,
)


# Step 3: Create the temporary workspace folder.
output_dir = (
    Path(__file__).resolve().parent
    / "test_runner"
    / "generated_tests"
)

output_dir.mkdir(parents=True, exist_ok=True)


# Step 4: Save the original source code.
source_file = output_dir / filename

source_file.write_text(
    code.strip() + "\n",
    encoding="utf-8",
)


# Step 5: Collect executable test code.
test_code_parts = []

for test_case in result.test_cases:
    current_test_code = test_case.test_code
    current_test_code = current_test_code.replace("\\n", "\n")

    if current_test_code.strip():
        test_code_parts.append(current_test_code)


# Step 6: Create a filename based on the source filename.
test_filename = f"test_{Path(filename).stem}.py"
test_file = output_dir / test_filename


# Step 7: Save tests only if executable code exists.
if test_code_parts:
    test_code = "\n\n".join(test_code_parts)

    test_file.write_text(
        test_code + "\n",
        encoding="utf-8",
    )

    print("Executable tests were generated and saved.")

else:
    if test_file.exists():
        test_file.unlink()

    print("No executable tests were generated.")

    print("Manual-testing status:")

    for test_case in result.test_cases:
        print(f"- {test_case.name}")
        print(f"  Expected result: {test_case.expected_result}")
        print(f"  Reason: {test_case.reason}")


# Step 8: Display the generated files.
print(f"Source file: {source_file}")
print(f"Generated tests: {test_file}")
print(f"Number of test cases: {len(result.test_cases)}")
