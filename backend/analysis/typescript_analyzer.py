"""
TypeScript source-code analyzer.

This module parses TypeScript without executing it.
It checks syntax, extracts function names, and counts lines.
"""

import tree_sitter_typescript as tstypescript
from tree_sitter import Language, Parser

from models import CodeAnalysisResult
from .code_analyzer import CodeAnalyzer


class TypeScriptAnalyzer(CodeAnalyzer):
    """Analyzes TypeScript source code."""

    def analyze(self, source_code: str) -> CodeAnalysisResult:
        """Return structured analysis results for TypeScript code."""

        try:
            # Load the TypeScript grammar.
            typescript_language = Language(tstypescript.language_typescript())

            # Create a parser configured for TypeScript.
            parser = Parser(typescript_language)

            # Parse the source code into a syntax tree.
            tree = parser.parse(source_code.encode("utf-8"))
            root = tree.root_node

            # Check whether the syntax tree contains errors.
            syntax_valid = not root.has_error

            # Store discovered function names.
            functions = []

            # Traverse the syntax tree.
            nodes = [root]

            while nodes:
                node = nodes.pop()

                # Extract ordinary function declarations.
                if node.type == "function_declaration":
                    name_node = node.child_by_field_name("name")

                    if name_node is not None:
                        functions.append(name_node.text.decode("utf-8"))

                # Visit all child nodes.
                nodes.extend(node.children)

            # Return the standardized analysis result.
            return CodeAnalysisResult(
                language="typescript",
                syntax_valid=syntax_valid,
                functions=functions,
                line_count=len(source_code.splitlines()),
                error=(
                    "TypeScript syntax error detected"
                    if not syntax_valid
                    else None
                ),
            )

        except Exception as error:
            # Return the same model even if analysis fails unexpectedly.
            return CodeAnalysisResult(
                language="typescript",
                syntax_valid=False,
                line_count=len(source_code.splitlines()),
                error=f"TypeScript analyzer failed: {error}",
            )
