from ai import review_code_quality

def test_code_quality_agent():
    code = """
    def calc(a, b):
        x = a * b
        y = a * b
        return x + y
    """

    print("\nTesting Code Quality Agent...")

    report = review_code_quality(
        code=code,
        language="python",
    )

    print("\n===== CODE QUALITY REPORT =====")
    print(report.model_dump_json(indent=2))

    # Verify that the summary is present.
    assert report.summary.strip(), "Report summary should not be empty."

    # Verify that all findings belong to code quality.
    for finding in report.findings:
        assert finding.category == "quality", (
            f"Unexpected finding category: {finding.category}"
        )

    print("\nCode Quality Agent test passed!")


if __name__ == "__main__":
    test_code_quality_agent()
