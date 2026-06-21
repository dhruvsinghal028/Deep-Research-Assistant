"""Script for testing Exa search integration."""

# TODO: Implement Exa search testing

"""
Simple Exa search smoke test.

Run:
uv run python scripts/test_exa_search.py
"""

from app.services.exa_service import exa_search


def main() -> None:
    query = "best smartwatch under 5000 in India that supports Bluetooth calling and GPS tracking"

    results = exa_search(
        query=query,
        num_results=3,
    )

    print(f"Query: {query}")
    print(f"Results returned: {len(results)}")
    print("-" * 80)

    for index, result in enumerate(results, start=1):
        print(f"\nResult {index}")
        print(f"Title: {result.get('title')}")
        print(f"URL: {result.get('url')}")
        print(f"Snippet: {result.get('snippet')}")
        print(f"Highlights: {result.get('highlights')}")
        print(f"Content preview: {result.get('content', '')[:500]}")


if __name__ == "__main__":
    main()
