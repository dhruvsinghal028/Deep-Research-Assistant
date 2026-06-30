"""
Exa search smoke test.

Run:
uv run python -m scripts.test_exa_search
"""

from app.services.exa_service import exa_search


def print_results(title: str, results: list[dict]) -> None:
    print("\n" + "=" * 100)
    print(title)
    print("=" * 100)

    print(f"Results returned: {len(results)}")

    for index, result in enumerate(results, start=1):
        print("\n" + "-" * 80)
        print(f"Result {index}")
        print(f"Title: {result.get('title')}")
        print(f"URL: {result.get('url')}")
        print(f"Published date: {result.get('published_date')}")
        print(f"Snippet: {result.get('snippet')}")
        print(f"Highlights: {result.get('highlights')}")
        print(f"Content preview: {result.get('content', '')[:500]}")


def main() -> None:
    query = "ASICS running shoes under 5000 India road running"

    latest_results = exa_search(
        query=query,
        num_results=2,
        freshness_requirement="latest_required",
    )

    print_results(
        title="latest_required test: should use maxAgeHours = 0",
        results=latest_results,
    )

    recent_results = exa_search(
        query=query,
        num_results=2,
        freshness_requirement="recent_preferred",
    )

    print_results(
        title="recent_preferred test: should use maxAgeHours = 168",
        results=recent_results,
    )

    timeless_results = exa_search(
        query=query,
        num_results=2,
        freshness_requirement="timeless_ok",
    )

    print_results(
        title="timeless_ok test: should use maxAgeHours = 168",
        results=timeless_results,
    )


if __name__ == "__main__":
    main()