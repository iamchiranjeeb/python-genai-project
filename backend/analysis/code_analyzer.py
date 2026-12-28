from typing import Protocol


class CodeAnalyzer(Protocol):
    def analyze(self, source_code: str) -> dict:
        ...