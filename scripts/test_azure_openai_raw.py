"""
Raw Azure OpenAI REST smoke test.

Run:
uv run python -m scripts.test_azure_openai_raw
"""

import httpx

from app.config import settings


def main() -> None:
    endpoint = settings.azure_openai_endpoint.rstrip("/")
    deployment = settings.azure_openai_deployment_name
    api_version = settings.azure_openai_api_version

    url = (
        f"{endpoint}/openai/deployments/"
        f"{deployment}/chat/completions"
        f"?api-version={api_version}"
    )

    print("Testing raw Azure OpenAI REST call...")
    print(f"URL: {url}")
    print(f"API key present: {bool(settings.azure_openai_api_key)}")

    headers = {
        "Content-Type": "application/json",
        "api-key": settings.azure_openai_api_key,
    }

    payload = {
        "messages": [
            {
                "role": "user",
                "content": "Reply with only: raw Azure OpenAI works",
            }
        ],
        "temperature": 0,
        "max_tokens": 20,
    }

    response = httpx.post(
        url,
        headers=headers,
        json=payload,
        timeout=30,
    )

    print(f"Status code: {response.status_code}")
    print(response.text)


if __name__ == "__main__":
    main()