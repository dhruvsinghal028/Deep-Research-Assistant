"""
OpenAI smoke test.

Run:
uv run python -m scripts.test_openai
"""

from app.config import settings
from app.services.llm_service import get_llm


def main() -> None:
    print("Testing OpenAI configuration...")
    print(f"Model name: {settings.openai_model_name}")
    print(f"API key present: {bool(settings.openai_api_key)}")
    print(f"API key length: {len(settings.openai_api_key)}")

    llm = get_llm()

    response = llm.invoke("Reply with only: OpenAI connection works")

    print("\nResponse:")
    print(response.content)


if __name__ == "__main__":
    main()