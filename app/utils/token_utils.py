"""
Token utility functions.

MVP note:
This module uses rough token estimation only.

Later, this can be replaced with model-specific token counting.
"""


def estimate_tokens(text: str) -> int:
    """
    Roughly estimate token count.

    Approximation:
        1 token ≈ 4 characters for English-like text.

    Args:
        text:
            Input text.

    Returns:
        Approximate token count.
    """

    if not text:
        return 0

    return max(1, len(text) // 4)


def is_within_token_budget(text: str, max_tokens: int) -> bool:
    """
    Check whether text is approximately within a token budget.

    Args:
        text:
            Input text.
        max_tokens:
            Maximum allowed approximate tokens.

    Returns:
        True if text is within budget, otherwise False.
    """

    return estimate_tokens(text) <= max_tokens