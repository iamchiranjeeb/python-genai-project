"""
Unified code analysis service.

This module selects the appropriate language analyzer
and returns a standardized analysis result.
"""

# Import the registry function that selects an analyzer.
from .registry import get_analyzer

# Import the common result model.
from models import CodeAnalysisResult


def analyze_code(
    source_code: str,
    language: str,
) -> CodeAnalysisResult:
    """
    Analyze source code using the appropriate language analyzer.

    Args:
        source_code: The code that needs to be analyzed.
        language: The programming language of the source code.

    Returns:
        A standardized CodeAnalysisResult object.
    """

    # Select the analyzer based on the requested language.
    analyzer = get_analyzer(language)

    # Run the selected analyzer and return its result.
    return analyzer.analyze(source_code)
