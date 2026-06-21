"""
Local graph smoke test.

This script tests:
1. Initial graph execution until human plan review interrupt
2. Resume with START_RESEARCH
3. Resume with EDIT_PLAN, then START_RESEARCH

Run:
uv run python -m scripts.run_local_research
"""

from pprint import pprint

from langgraph.types import Command

from app.graph.graph_builder import build_research_graph


THREAD_ID_START_RESEARCH = "local-test-start-research"
THREAD_ID_EDIT_PLAN = "local-test-edit-plan"


SAMPLE_QUERY = (
    "Find me the best smartwatch under 5000 in India that supports "
    "Bluetooth calling, sports features, and GPS tracking."
)


def print_section(title: str) -> None:
    """
    Print a readable section divider.
    """

    print("\n" + "=" * 100)
    print(title)
    print("=" * 100)


def print_interrupt_or_result(result: dict) -> None:
    """
    Print graph output in a readable way.

    LangGraph interrupt output usually appears under the '__interrupt__' key.
    """

    if "__interrupt__" in result:
        print("\nGraph paused at interrupt.")
        print("\nInterrupt payload:")
        pprint(result["__interrupt__"])
        return

    print("\nGraph returned result:")
    pprint(result)


def run_until_plan_review(graph, thread_id: str) -> dict:
    """
    Start the graph and expect it to pause at human plan review.
    """

    initial_state = {
        "user_query": SAMPLE_QUERY,
        "followup_round": 0,
        "errors": [],
        "cost_trace": [],
    }

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    result = graph.invoke(
        initial_state,
        config=config,
    )

    return result


def test_start_research_flow() -> None:
    """
    Step 14:
    Test approving the generated plan with START_RESEARCH.
    """

    print_section("STEP 14: TEST START_RESEARCH FLOW")

    graph = build_research_graph()

    config = {
        "configurable": {
            "thread_id": THREAD_ID_START_RESEARCH,
        }
    }

    print("\n1. Starting graph until plan review interrupt...")
    first_result = run_until_plan_review(
        graph=graph,
        thread_id=THREAD_ID_START_RESEARCH,
    )
    print_interrupt_or_result(first_result)

    print("\n2. Resuming graph with START_RESEARCH...")
    resumed_result = graph.invoke(
        Command(
            resume={
                "action": "START_RESEARCH",
            }
        ),
        config=config,
    )

    print("\n3. Final result after START_RESEARCH:")
    print_interrupt_or_result(resumed_result)

    final_report = resumed_result.get("final_report")

    if final_report:
        print("\nFinal report preview:")
        print(final_report[:2000])


def test_edit_plan_flow() -> None:
    """
    Step 15:
    Test editing the plan, receiving a revised plan, then starting research.
    """

    print_section("STEP 15: TEST EDIT_PLAN FLOW")

    graph = build_research_graph()

    config = {
        "configurable": {
            "thread_id": THREAD_ID_EDIT_PLAN,
        }
    }

    print("\n1. Starting graph until first plan review interrupt...")
    first_result = run_until_plan_review(
        graph=graph,
        thread_id=THREAD_ID_EDIT_PLAN,
    )
    print_interrupt_or_result(first_result)

    print("\n2. Resuming graph with EDIT_PLAN feedback...")
    edit_result = graph.invoke(
        Command(
            resume={
                "action": "EDIT_PLAN",
                "feedback": (
                    "Also include Amazon and Flipkart reviews if available, "
                    "and avoid recommending unknown brands unless they clearly "
                    "meet the GPS and Bluetooth calling requirements."
                ),
            }
        ),
        config=config,
    )

    print("\n3. Result after EDIT_PLAN:")
    print_interrupt_or_result(edit_result)

    print("\n4. Resuming revised plan with START_RESEARCH...")
    final_result = graph.invoke(
        Command(
            resume={
                "action": "START_RESEARCH",
            }
        ),
        config=config,
    )

    print("\n5. Final result after revised START_RESEARCH:")
    print_interrupt_or_result(final_result)

    final_report = final_result.get("final_report")

    if final_report:
        print("\nFinal report preview:")
        print(final_report[:2000])


def main() -> None:
    """
    Run local graph tests.

    During early development, you can comment out either test if you only want
    to test one path.
    """

    # test_start_research_flow()
    test_edit_plan_flow()

    # Uncomment this when START_RESEARCH flow works.
    # test_edit_plan_flow()


if __name__ == "__main__":
    main()