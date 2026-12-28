"""
Analyzer registry.

This module selects the appropriate analyzer based
on the requested programming language.
"""

# Import the analyzer implementations.
from .python_analyzer import PythonAnalyzer
from .javascript_analyzer import JavaScriptAnalyzer
from .typescript_analyzer import TypeScriptAnalyzer

# Map language names and aliases to their analyzer classes.
ANALYZERS = {
    "python": PythonAnalyzer,
    "javascript": JavaScriptAnalyzer,
    "js": JavaScriptAnalyzer,
    "ts":TypeScriptAnalyzer,
    "typescript":TypeScriptAnalyzer
}


def get_analyzer(language: str):
    """
    Return an analyzer instance for the given language.

    Args:
        language: The requested programming language.

    Returns:
        An instance of the matching analyzer.

    Raises:
        ValueError: If the language is not supported.
    """

    # Normalize the input, so " JS " becomes "js".
    language = language.strip().lower()

    # Look up the analyzer class in the registry.
    analyzer_class = ANALYZERS.get(language)

    # Reject languages that have not been registered.
    if analyzer_class is None:
        raise ValueError(f"Unsupported language: {language}")

    # Instantiate and return the selected analyzer.
    return analyzer_class()
