"""LangGraph workflow graph construction."""

"""
LangGraph builder for the Deep Research Assistant workflow.

This file wires together:
- state
- nodes
- edges
- conditional routing
- PostgreSQL-backed checkpointer

Current persistence note:
We use a Neon/PostgreSQL-backed LangGraph checkpointer so that
human-in-the-loop interrupts can be resumed using the same session_id/thread_id,
even after the server restarts.
"""

from langgraph.graph import END, START, StateGraph

from app.graph.edges import route_after_gap_check, route_after_plan_review
from app.graph.state import ResearchState
from app.memory.checkpointer import get_checkpointer

from app.nodes.evidence import analyse_evidence, gap_check
from app.nodes.human_review import human_plan_review_interrupt
from app.nodes.planning import create_or_revise_research_plan
from app.nodes.query_understanding import classify_query_and_extract_constraints
from app.nodes.report import final_output, verify_report, write_report
from app.nodes.research_tasks import (
    apply_search_budget,
    decompose_plan_into_tasks,
    generate_followup_queries,
    generate_search_queries,
)
from app.nodes.routing import route_research_type
from app.nodes.search import run_web_search
from app.nodes.sources import (
    extract_source_content,
    score_and_deduplicate_sources,
    select_best_sources,
)
from app.nodes.synthesis import synthesise_findings


def build_research_graph():
    """
    Build and compile the Deep Research Assistant LangGraph workflow.

    Flow:

    START
    -> classify_query_and_extract_constraints
    -> create_or_revise_research_plan
    -> human_plan_review_interrupt

    Human decision:
    - EDIT_PLAN -> create_or_revise_research_plan
    - START_RESEARCH -> route_research_type

    Research flow:
    -> decompose_plan_into_tasks
    -> apply_search_budget
    -> generate_search_queries
    -> run_web_search
    -> select_best_sources
    -> extract_source_content
    -> score_and_deduplicate_sources
    -> analyse_evidence
    -> gap_check

    Gap decision:
    - need more research -> generate_followup_queries -> run_web_search
    - enough evidence -> synthesise_findings

    Final flow:
    -> write_report
    -> verify_report
    -> final_output
    -> END
    """

    builder = StateGraph(ResearchState)

    # =========================================================
    # Register nodes
    # =========================================================

    builder.add_node(
        "classify_query_and_extract_constraints",
        classify_query_and_extract_constraints,
    )

    builder.add_node(
        "create_or_revise_research_plan",
        create_or_revise_research_plan,
    )

    builder.add_node(
        "human_plan_review_interrupt",
        human_plan_review_interrupt,
    )

    builder.add_node(
        "route_research_type",
        route_research_type,
    )

    builder.add_node(
        "decompose_plan_into_tasks",
        decompose_plan_into_tasks,
    )

    builder.add_node(
        "generate_search_queries",
        generate_search_queries,
    )

    builder.add_node(
        "apply_search_budget",
        apply_search_budget,
    )

    builder.add_node(
        "run_web_search",
        run_web_search,
    )

    builder.add_node(
        "select_best_sources",
        select_best_sources,
    )

    builder.add_node(
        "extract_source_content",
        extract_source_content,
    )

    builder.add_node(
        "score_and_deduplicate_sources",
        score_and_deduplicate_sources,
    )

    builder.add_node(
        "analyse_evidence",
        analyse_evidence,
    )

    builder.add_node(
        "gap_check",
        gap_check,
    )

    builder.add_node(
        "generate_followup_queries",
        generate_followup_queries,
    )

    builder.add_node(
        "synthesise_findings",
        synthesise_findings,
    )

    builder.add_node(
        "write_report",
        write_report,
    )

    builder.add_node(
        "verify_report",
        verify_report,
    )

    builder.add_node(
        "final_output",
        final_output,
    )

    # =========================================================
    # Main graph flow
    # =========================================================

    builder.add_edge(
        START,
        "classify_query_and_extract_constraints",
    )

    builder.add_edge(
        "classify_query_and_extract_constraints",
        "create_or_revise_research_plan",
    )

    builder.add_edge(
        "create_or_revise_research_plan",
        "human_plan_review_interrupt",
    )

    # =========================================================
    # Human review conditional routing
    # =========================================================

    builder.add_conditional_edges(
        "human_plan_review_interrupt",
        route_after_plan_review,
        {
            "create_or_revise_research_plan": "create_or_revise_research_plan",
            "route_research_type": "route_research_type",
            "human_plan_review_interrupt": "human_plan_review_interrupt",
        },
    )

    # =========================================================
    # Research execution flow
    # =========================================================

    builder.add_edge(
        "route_research_type",
        "decompose_plan_into_tasks",
    )

    builder.add_edge(
        "decompose_plan_into_tasks",
        "apply_search_budget",
    )

    builder.add_edge(
        "apply_search_budget",
        "generate_search_queries",
    )

    builder.add_edge(
        "generate_search_queries",
        "run_web_search",
    )

    builder.add_edge(
        "run_web_search",
        "select_best_sources",
    )

    builder.add_edge(
        "select_best_sources",
        "extract_source_content",
    )

    builder.add_edge(
        "extract_source_content",
        "score_and_deduplicate_sources",
    )

    builder.add_edge(
        "score_and_deduplicate_sources",
        "analyse_evidence",
    )

    builder.add_edge(
        "analyse_evidence",
        "gap_check",
    )

    # =========================================================
    # Gap check conditional routing
    # =========================================================

    builder.add_conditional_edges(
        "gap_check",
        route_after_gap_check,
        {
            "generate_followup_queries": "generate_followup_queries",
            "synthesise_findings": "synthesise_findings",
        },
    )

    builder.add_edge(
        "generate_followup_queries",
        "run_web_search",
    )

    # =========================================================
    # Final synthesis and report flow
    # =========================================================

    builder.add_edge(
        "synthesise_findings",
        "write_report",
    )

    builder.add_edge(
        "write_report",
        "verify_report",
    )

    builder.add_edge(
        "verify_report",
        "final_output",
    )

    builder.add_edge(
        "final_output",
        END,
    )

    # =========================================================
    # Compile graph with PostgreSQL checkpointer
    # =========================================================

    graph = builder.compile(
        checkpointer=get_checkpointer(),
    )

    return graph