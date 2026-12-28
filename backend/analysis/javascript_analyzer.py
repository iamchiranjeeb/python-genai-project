"""
JavaScript source-code analyzer.

This module analyzes JavaScript code without executing it.
It checks syntax, extracts function names, and counts lines.
"""

import tree_sitter_javascript as tsjavascript
from tree_sitter import Language, Parser

from models import CodeAnalysisResult
from .code_analyzer import CodeAnalyzer


class JavaScriptAnalyzer(CodeAnalyzer):
    """Analyzes JavaScript source code."""

    def analyze(self, source_code: str) -> CodeAnalysisResult:
        """Return structured analysis results for JavaScript code."""

        try:
            # Initialize the JavaScript language and parser.
            javascript_language = Language(tsjavascript.language())
            parser = Parser(javascript_language)

            # Parse the source code into a syntax tree.
            tree = parser.parse(source_code.encode("utf-8"))
            root = tree.root_node

            # Check whether the syntax tree contains errors.
            syntax_valid = not root.has_error

            # Store discovered function names.
            functions = []

            # Traverse every node in the syntax tree.
            nodes = [root]

            while nodes:
                node = nodes.pop()

                # Find ordinary function declarations.
                if node.type == "function_declaration":
                    name_node = node.child_by_field_name("name")

                    # Extract the function name from the source.
                    if name_node is not None:
                        functions.append(name_node.text.decode("utf-8"))

                # Add child nodes for further inspection.
                nodes.extend(node.children)

            # Return the analysis result using the Pydantic model.
            return CodeAnalysisResult(
                language="javascript",
                syntax_valid=syntax_valid,
                functions=functions,
                line_count=len(source_code.splitlines()),
                error=(
                    "JavaScript syntax error detected"
                    if not syntax_valid
                    else None
                ),
            )

        except Exception as error:
            # Return a consistent result if an unexpected error occurs.
            return CodeAnalysisResult(
                language="javascript",
                syntax_valid=False,
                line_count=len(source_code.splitlines()),
                error=f"JavaScript analyzer failed: {error}",
            )
