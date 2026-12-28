from backend import CodeAnalyzer,PythonAnalyzer


"""
Test that PythonAnalyzer follows the CodeAnalyzer interface
and correctly analyzes Python source code.
"""

# Create our Python-specific analyzer.
analyzer = PythonAnalyzer()

# Check that PythonAnalyzer provides the required interface.
# Protocol is used here for a type/design check.
def check_analyzer(analyzer: CodeAnalyzer) -> None:
    """Accept any analyzer that follows the CodeAnalyzer contract."""
    result = analyzer.analyze("def add(a, b):\n    return a + b")
    print(result)


# Run the check.
check_analyzer(analyzer)

print("")
print("")