"""
Application configuration.

Loads environment variables from .env using pydantic-settings.
"""

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Azure OpenAI configuration
    # azure_openai_api_key: str
    # azure_openai_endpoint: str
    # azure_openai_api_version: str
    # azure_openai_deployment_name: str
    # # azure_openai_model_name: str | None = None
    # azure_openai_model_name: str = "gpt-4o-mini"

    # OpenAI configuration
    openai_api_key: str
    openai_model_name: str = "gpt-4.1"


    # Exa search configuration
    exa_api_key: str
    exa_search_endpoint: str = "https://api.exa.ai/search"


    # LangGraph checkpoint persistence configuration
    database_url: str | None = None
    checkpoint_backend: str = "postgres"
    checkpoint_setup_on_start: bool = True

    # Optional LangSmith / LangChain tracing configuration
    # Not required for MVP.
    # langchain_tracing_v2: str | None = None
    # langchain_api_key: str | None = None
    # langchain_project: str | None = "deep-research-assistant"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()