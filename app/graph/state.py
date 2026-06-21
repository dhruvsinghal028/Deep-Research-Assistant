"""LangGraph state definition."""

# TODO: Define state schema using TypedDict or BaseModel


"""
State definition for the Deep Research Assistant LangGraph workflow.

This file defines the shared graph state used across all nodes.
Each node reads from and writes to this state as the workflow progresses.

MVP note:
- This state is designed for the current single-session MVP.
- Long-term memory, Neon PostgreSQL, pgvector, and thread continuation
  will be added later as enhancements.
"""

from typing import Any, Literal, Optional, TypedDict
from typing_extensions import Annotated

import operator

from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages


class ResearchState(TypedDict, total=False):
    # =========================================================
    # Node: API layer / graph input
    # Used by:
    # - classify_query_and_extract_constraints
    # - create_or_revise_research_plan
    # - generate_search_queries
    # - analyse_evidence
    # - write_report
    #
    # Purpose:
    # Original user query submitted to the research assistant.
    # Example:
    # "Find me the best smartwatch under 5000 in India with Bluetooth calling."
    # =========================================================
    user_query: str

    # =========================================================
    # Node: receive/final output handling
    # Used by:
    # - final_output
    # - optional future conversation handling
    #
    # Purpose:
    # Current session conversation history.
    #
    # We use BaseMessage because LangChain natively works with
    # HumanMessage, AIMessage, SystemMessage, etc.
    #
    # We use operator.add instead of add_messages because we want
    # exact append-only message history. operator.add simply
    # concatenates the old message list with the new message list
    # and does not replace messages based on message IDs.
    # =========================================================
    conversation_messages: Annotated[list[BaseMessage], operator.add]

    # =========================================================
    # Node: classify_query_and_extract_constraints
    #
    # Purpose:
    # Classifies the user query into one of the five supported MVP use cases.
    # This decides the overall research strategy.
    # =========================================================
    query_type: Literal[
        "product_discovery",
        "job_market_mapping",
        "academic_research",
        "travel_planning",
        "general_search",
    ]

    # =========================================================
    # Node: classify_query_and_extract_constraints
    #
    # Purpose:
    # Stores extracted user requirements and filters.
    #
    # Examples:
    # Product:
    # {
    #   "budget": "under ₹5000",
    #   "location": "India",
    #   "must_have_features": ["Bluetooth calling", "sports features"]
    # }
    #
    # Travel:
    # {
    #   "destination": "Goa",
    #   "duration": "4 days",
    #   "interests": ["beaches", "food", "nightlife"]
    # }
    # =========================================================
    constraints: dict[str, Any]

    # =========================================================
    # Node: classify_query_and_extract_constraints
    #
    # Purpose:
    # Tells the search/query generation nodes how current the information
    # needs to be.
    #
    # latest_required:
    #   Use when prices, availability, jobs, news, or current market data matter.
    #
    # recent_preferred:
    #   Use when recent information is helpful but not mandatory.
    #
    # timeless_ok:
    #   Use when stable/general knowledge is acceptable.
    # =========================================================
    freshness_requirement: Literal[
        "latest_required",
        "recent_preferred",
        "timeless_ok",
    ]

    # =========================================================
    # Node: classify_query_and_extract_constraints
    # Used by:
    # - synthesise_findings
    # - write_report
    #
    # Purpose:
    # Decides the expected final report structure.
    #
    # ranked_comparison:
    #   Product comparison style output.
    #
    # market_mapping_table:
    #   Job/company market mapping style output.
    #
    # academic_summary:
    #   Academic/literature review style output.
    #
    # travel_itinerary:
    #   Travel plan/itinerary style output.
    #
    # general_report:
    #   Default structured research report.
    # =========================================================
    output_format: Literal[
        "ranked_comparison",
        "market_mapping_table",
        "academic_summary",
        "travel_itinerary",
        "general_report",
    ]

    # =========================================================
    # Node: create_or_revise_research_plan
    # Used by:
    # - human_plan_review_interrupt
    # - decompose_plan_into_tasks
    #
    # Purpose:
    # Human-reviewable research plan generated by the planner node.
    # If the user chooses EDIT_PLAN, this same field is replaced with
    # the revised plan.
    # =========================================================
    plan: dict[str, Any]

    # =========================================================
    # Node: create_or_revise_research_plan
    #
    # Purpose:
    # Tracks how many times the plan has been generated/revised.
    #
    # Example:
    # First plan = 1
    # First revision = 2
    # Second revision = 3
    # =========================================================
    plan_version: int

    # =========================================================
    # Node: human_plan_review_interrupt
    # Used by:
    # - create_or_revise_research_plan
    # - route_after_plan_review in graph/edges.py
    #
    # Purpose:
    # Stores the human decision after plan review.
    #
    # Expected examples:
    # {"action": "START_RESEARCH"}
    #
    # or:
    # {
    #   "action": "EDIT_PLAN",
    #   "feedback": "Also include Amazon and Flipkart reviews."
    # }
    # =========================================================
    human_decision: Optional[dict[str, Any]]

    # =========================================================
    # Node: route_research_type
    # Used by:
    # - decompose_plan_into_tasks
    # - generate_search_queries
    # - apply_search_budget
    # - run_web_search
    #
    # Purpose:
    # Internal routing value derived from query_type.
    # This helps later nodes adapt behaviour based on the research category.
    # =========================================================
    research_route: Literal[
        "product_route",
        "job_route",
        "academic_route",
        "travel_route",
        "general_route",
    ]

    # =========================================================
    # Node: decompose_plan_into_tasks
    # Used by:
    # - generate_search_queries
    #
    # Purpose:
    # Breaks the approved research plan into smaller executable research tasks.
    #
    # Example:
    # [
    #   {
    #     "task_id": "T1",
    #     "goal": "Find smartwatches under ₹5000 available in India",
    #     "priority": "high"
    #   }
    # ]
    # =========================================================
    research_tasks: list[dict[str, Any]]

    # =========================================================
    # Node: generate_search_queries
    # Also updated by:
    # - generate_followup_queries
    # Used by:
    # - apply_search_budget
    # - run_web_search
    #
    # Purpose:
    # Search queries generated for each research task.
    # This supports multi-query search.
    #
    # Important:
    # search_queries are linked to research_tasks using task_id.
    #
    # Example:
    # [
    #   {
    #     "task_id": "T1",
    #     "query": "best smartwatch under 5000 India Bluetooth calling",
    #     "purpose": "Find candidate products"
    #   }
    # ]
    # =========================================================
    search_queries: list[dict[str, Any]]

    # =========================================================
    # Node: apply_search_budget
    # Used by:
    # - run_web_search
    # - select_best_sources
    # - gap_check
    # - route_after_gap_check in graph/edges.py
    #
    # Purpose:
    # Controls search cost and prevents the agent from making too many
    # search/extraction calls.
    #
    # Example:
    # {
    #   "max_queries": 4,
    #   "max_results_per_query": 5,
    #   "max_sources_to_extract": 6,
    #   "max_followup_rounds": 1
    # }
    # =========================================================
    search_budget: dict[str, int]

    # =========================================================
    # Node: run_web_search
    # Used by:
    # - select_best_sources
    #
    # Purpose:
    # Raw results returned by the web search provider.
    # For MVP, this will come from Exa.
    #
    # This may include:
    # - title
    # - URL
    # - snippet
    # - text/content if available
    # - highlights if available
    # =========================================================
    raw_search_results: list[dict[str, Any]]

    # =========================================================
    # Node: select_best_sources
    # Used by:
    # - extract_source_content
    #
    # Purpose:
    # Best sources selected from raw_search_results.
    # This filters out weak, duplicate, irrelevant, or low-value results.
    # =========================================================
    selected_sources: list[dict[str, Any]]

    # =========================================================
    # Node: extract_source_content
    # Used by:
    # - score_and_deduplicate_sources
    #
    # Purpose:
    # Normalised readable content prepared from selected sources.
    #
    # This gives later nodes a consistent format regardless of whether the
    # search provider returned snippet, text, highlights, or full content.
    # =========================================================
    extracted_sources: list[dict[str, Any]]

    # =========================================================
    # Node: score_and_deduplicate_sources
    # Used by:
    # - analyse_evidence
    #
    # Purpose:
    # Sources after scoring, filtering, and duplicate removal.
    #
    # Typical scoring dimensions:
    # - relevance
    # - credibility
    # - freshness
    # - usefulness
    # =========================================================
    scored_sources: list[dict[str, Any]]

    # =========================================================
    # Node: analyse_evidence
    # Used by:
    # - gap_check
    # - synthesise_findings
    # - write_report
    # - verify_report
    #
    # Purpose:
    # Source-backed factual claims extracted from scored sources.
    #
    # Example:
    # {
    #   "evidence_id": "E1",
    #   "source_id": "S1",
    #   "claim": "Watch X supports Bluetooth calling.",
    #   "supporting_text": "Bluetooth calling supported...",
    #   "source_url": "https://example.com",
    #   "confidence": "high"
    # }
    # =========================================================
    evidence: list[dict[str, Any]]

    # =========================================================
    # Node: analyse_evidence
    # Used by:
    # - gap_check
    # - synthesise_findings
    #
    # Purpose:
    # Structured interpretation of the evidence.
    #
    # evidence = source-backed facts
    # analysis = organised interpretation of those facts
    #
    # Example for product discovery:
    # {
    #   "shortlisted_products": [...],
    #   "uncertainties": [...]
    # }
    # =========================================================
    analysis: dict[str, Any]

    # =========================================================
    # Node: gap_check
    # Used by:
    # - route_after_gap_check in graph/edges.py
    # - generate_followup_queries
    #
    # Purpose:
    # Decides whether enough evidence exists or whether another focused
    # search round is needed.
    #
    # Example:
    # {
    #   "need_more_research": true,
    #   "missing_items": ["GPS/map navigation support is unclear"],
    #   "reason": "Current evidence confirms Bluetooth calling but not GPS."
    # }
    # =========================================================
    gap_check: dict[str, Any]

    # =========================================================
    # Node: generate_followup_queries
    # Used by:
    # - route_after_gap_check in graph/edges.py
    #
    # Purpose:
    # Tracks the number of follow-up research rounds.
    # Prevents infinite loops.
    # =========================================================
    followup_round: int

    # =========================================================
    # Node: synthesise_findings
    # Used by:
    # - write_report
    #
    # Purpose:
    # Final reasoning layer created from evidence and analysis.
    #
    # analysis = detailed breakdown
    # synthesis = final answer logic/recommendation
    # =========================================================
    synthesis: dict[str, Any]

    # =========================================================
    # Node: write_report
    # Used by:
    # - verify_report
    #
    # Purpose:
    # First generated Markdown report.
    # This is not considered final until verification passes.
    # =========================================================
    draft_report: str

    # =========================================================
    # Node: verify_report
    #
    # Purpose:
    # Stores verification result after checking draft_report against evidence.
    #
    # Example:
    # {
    #   "status": "needs_revision",
    #   "unsupported_claims": [...],
    #   "missing_constraints": [...],
    #   "suggested_fixes": [...]
    # }
    # =========================================================
    verification_result: dict[str, Any]

    # =========================================================
    # Node: verify_report
    # Used by:
    # - final_output
    #
    # Purpose:
    # Final corrected report after verification.
    # This is the response shown to the user.
    # =========================================================
    final_report: str

    # =========================================================
    # Node: all nodes
    #
    # Purpose:
    # Operational error tracking.
    # Any node can append error details here without overwriting previous errors.
    # =========================================================
    errors: Annotated[list[dict[str, Any]], operator.add]

    # =========================================================
    # Node: run_web_search / apply_search_budget / future cost tracking nodes
    #
    # Purpose:
    # Tracks approximate search/tool usage for cost awareness.
    # Any node can append usage details here.
    # =========================================================
    cost_trace: Annotated[list[dict[str, Any]], operator.add]