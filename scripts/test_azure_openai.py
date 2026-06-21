"""
Azure OpenAI smoke test.

Run:
uv run python -m scripts.test_azure_openai
"""

from app.services.llm_service import get_llm
from app.config import settings


def main() -> None:
    print("Testing Azure OpenAI configuration...")
    print(f"Endpoint: {settings.azure_openai_endpoint}")
    print(f"API version: {settings.azure_openai_api_version}")
    print(f"Deployment name: {settings.azure_openai_deployment_name}")
    print(f"Model name: {settings.azure_openai_model_name}")
    print(f"API key present: {bool(settings.azure_openai_api_key)}")

    llm = get_llm()

    response = llm.invoke("Reply with only: Azure OpenAI connection works")

    print("\nResponse:")
    print(response.content)


if __name__ == "__main__":
    main()