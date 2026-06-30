# """LLM integration service for AzureOpenAI and LangChain."""

# # TODO: Implement LLM service with prompt templates and chain calling

"""
LLM service.

This module centralises Azure OpenAI chat model creation.

All LLM-based graph nodes should call get_llm() instead of directly
creating model clients inside node files.
"""

from functools import lru_cache
from typing import TypeVar

from langchain_openai import AzureChatOpenAI

from pydantic import BaseModel

from app.config import settings


StructuredModelT = TypeVar("StructuredModelT", bound=BaseModel)


# @lru_cache(maxsize=1)
# def get_llm() -> AzureChatOpenAI:
#     """
#     Return a cached Azure OpenAI chat model client.
#     """

#     return AzureChatOpenAI(
#         azure_endpoint=settings.azure_openai_endpoint,
#         api_key=settings.azure_openai_api_key,
#         api_version=settings.azure_openai_api_version,
#         azure_deployment=settings.azure_openai_deployment_name,
#         model=settings.azure_openai_model_name,
#         temperature=0,
#         max_retries=2,
#         timeout=60,
#     )


# def get_structured_llm(schema: type[StructuredModelT]):
#     """
#     Return an Azure OpenAI model wrapped for structured output.

#     We explicitly use method='function_calling' because our MVP schemas
#     contain flexible fields such as dict[str, Any]. Native JSON-schema
#     structured output is stricter and can reject open-ended dictionaries.
#     """

#     return get_llm().with_structured_output(
#         schema,
#         method="function_calling",
#     )

"""
LLM service.

This module centralises OpenAI chat model creation.

All LLM-based graph nodes should call get_llm() or get_structured_llm()
instead of directly creating model clients inside node files.
"""


from langchain_openai import ChatOpenAI


@lru_cache(maxsize=1)
def get_llm() -> ChatOpenAI:
    """
    Return a cached OpenAI chat model client.

    Required environment variables:
    - OPENAI_API_KEY

    Optional:
    - OPENAI_MODEL_NAME
    """

    return ChatOpenAI(
        model=settings.openai_model_name,
        api_key=settings.openai_api_key,
        temperature=0,
        max_retries=2,
        timeout=60,
    )


def get_structured_llm(schema: type[StructuredModelT]):
    """
    Return an OpenAI model wrapped for structured output.

    We explicitly use method='function_calling' because the MVP schemas
    contain flexible fields such as dict[str, Any]. This avoids strict
    JSON-schema issues with open-ended dictionaries.
    """

    return get_llm().with_structured_output(
        schema,
        method="function_calling",
    )