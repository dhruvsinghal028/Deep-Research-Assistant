"""Evidence and fact schemas."""

# TODO: Define evidence schemas

"""
Pydantic schemas for evidence extraction and evidence sufficiency checking.
"""

from typing import Literal

from pydantic import BaseModel, Field


class EvidenceItem(BaseModel):
    """
    A source-backed factual claim extracted from a scored source.
    """

    evidence_id: str = Field(
        description="Unique identifier for the evidence item, such as E1."
    )

    source_id: str = Field(
        description="The source this evidence item came from."
    )

    source_url: str = Field(
        description="URL of the source supporting the claim."
    )

    claim: str = Field(
        description="The factual claim extracted from the source."
    )

    supporting_text: str = Field(
        description="Exact or near-exact text supporting the claim."
    )

    confidence: Literal["low", "medium", "high"] = Field(
        description="Confidence level based on source clarity and relevance."
    )


class ResearchAnalysis(BaseModel):
    """
    Structured analysis created from evidence.
    """

    summary: str = Field(
        description="Short summary of the current analysis."
    )

    evidence: list[EvidenceItem] = Field(
        description="List of source-backed evidence items."
    )

    key_findings: list[str] = Field(
        default_factory=list,
        description="Important findings derived from the evidence.",
    )

    uncertainties: list[str] = Field(
        default_factory=list,
        description="Important unknowns, caveats, or missing information.",
    )


class GapCheck(BaseModel):
    """
    Result of checking whether the current evidence is sufficient.
    """

    need_more_research: bool = Field(
        description="Whether more research is needed before synthesis."
    )

    missing_items: list[str] = Field(
        default_factory=list,
        description="Important missing information or unanswered constraints.",
    )

    reason: str = Field(
        description="Reason for the gap-check decision."
    )
