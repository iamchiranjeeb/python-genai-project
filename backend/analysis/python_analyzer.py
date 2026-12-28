
"""
Python source-code analyzer.

This module inspects Python code without executing it.
For now, it extracts:
1. Function names
2. Total number of source-code lines

We use Python's built-in `ast` module to understand the
structure of the source code.
"""

import ast
from models import CodeAnalysisResult
from .code_analyzer import CodeAnalyzer

class PythonAnalyzer(CodeAnalyzer):
    """
    Analyzes Python source code and returns basic information.

    This class implements the `analyze()` method required by
    our CodeAnalyzer interface.
    """

    def analyze(self, source_code: str) -> CodeAnalysisResult:
        try:
            """
                Analyze source code.

                Returns:
                    A dictionary containing either analysis results
                    or details about a syntax error.
            """

            # Try to parse the source code into an Abstract Syntax Tree.
            try:
                tree = ast.parse(source_code)

            # Invalid Python syntax causes ast.parse() to raise SyntaxError.
            except SyntaxError as error:
                return CodeAnalysisResult(
                    language="python",
                    syntax_valid=False,
                    error=error.msg,
                    line_number=error.lineno,
                    line_count=len(source_code.splitlines()),
                )

            # If parsing succeeds, collect the function names.
            functions = []

            for node in ast.walk(tree):
                # Regular function definitions use ast.FunctionDef.
                if isinstance(node, ast.FunctionDef):
                    functions.append(node.name)

                # Async functions use a different AST node type.
                elif isinstance(node, ast.AsyncFunctionDef):
                    functions.append(node.name)

            # Pydantic validates the returned data against our schema.
            return CodeAnalysisResult(
                language="python",
                syntax_valid=True,
                functions=functions,
                line_count=len(source_code.splitlines()),
            )
        except Exception as e:
            return CodeAnalysisResult(
                language="python",
                syntax_valid=False,
                line_count=len(source_code.splitlines()),
                error=f"Python analyzer failed: {error}",
            )

if __name__ == "__main__":


    """Test PythonAnalyzer with valid and invalid Python code."""

    import textwrap

    # Create the analyzer.
    analyzer = PythonAnalyzer()

    # Case 1: Valid Python code.
    # dedent() removes indentation added by the surrounding test code.
    valid_code = textwrap.dedent("""
        def add(a, b):
            return a + b
    """).strip()

    print("Valid code result:")
    print(analyzer.analyze(valid_code))

    # Case 2: Invalid Python code.
    invalid_code = textwrap.dedent("""
        def add(:
            return a + b
    """).strip()

    print("\nInvalid code result:")
    print(analyzer.analyze(invalid_code))
