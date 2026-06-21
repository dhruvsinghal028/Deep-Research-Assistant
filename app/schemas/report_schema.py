"""Research report schemas."""

# TODO: Define report schemas


"""
Pydantic schemas for synthesis and report verification.
"""

from typing import Optional, Literal

from pydantic import BaseModel, Field


class ResearchSynthesis(BaseModel):
    """
    Final reasoning layer before writing the report.
    """

    short_answer: str = Field(
        description="Brief direct answer to the user's query."
    )

    key_findings: list[str] = Field(
        description="Key findings from the analysis."
    )

    recommendation: Optional[str] = Field(
        default=None,
        description="Final recommendation, if applicable.",
    )

    limitations: list[str] = Field(
        default_factory=list,
        description="Limitations, caveats, or uncertainties to mention.",
    )


class ReportVerification(BaseModel):
    """
    Verification result for checking draft report against evidence.
    """

    status: Literal["passed", "needs_revision"] = Field(
        description="Whether the report passed verification."
    )

    has_critical_issues: bool = Field(
        description="Whether the report contains issues that must be fixed."
    )

    unsupported_claims: list[str] = Field(
        default_factory=list,
        description="Claims in the report that are not supported by evidence.",
    )

    missing_constraints: list[str] = Field(
        default_factory=list,
        description="User constraints not adequately addressed in the report.",
    )

    suggested_fixes: list[str] = Field(
        default_factory=list,
        description="Suggested changes to improve the report.",
    )