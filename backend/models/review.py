from typing import Literal
from pydantic import BaseModel, Field


class ReviewFinding(BaseModel):
    category: Literal["bug", "security", "quality", "testing"]
    severity: Literal["critical", "high", "medium", "low", "info"]
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    line_number: int | None = Field(default=None, ge=1)
    suggested_fix: str | None = None


class CodeReviewReport(BaseModel):
    summary: str
    findings: list[ReviewFinding] = Field(default_factory=list)
