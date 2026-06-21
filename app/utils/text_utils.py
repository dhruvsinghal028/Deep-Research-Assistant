"""
Text utility functions.

Used for preparing source content before sending it to the LLM.
"""


def truncate_text(text: str, max_chars: int = 8000) -> str:
    """
    Truncate long text to a maximum number of characters.

    This helps keep prompts within a reasonable size.

    Args:
        text:
            Input text to truncate.
        max_chars:
            Maximum number of characters to keep.

    Returns:
        Truncated text if it exceeds max_chars, otherwise original text.
    """

    if not text:
        return ""

    if max_chars <= 0:
        return ""

    if len(text) <= max_chars:
        return text

    return text[:max_chars].rstrip() + "\n\n...[truncated]"


def normalise_whitespace(text: str) -> str:
    """
    Normalise excessive whitespace in text.

    Args:
        text:
            Raw input text.

    Returns:
        Text with repeated whitespace collapsed.
    """

    if not text:
        return ""

    return " ".join(text.split())


def safe_preview(text: str, max_chars: int = 500) -> str:
    """
    Return a short preview of text for logging/debugging.

    Args:
        text:
            Text to preview.
        max_chars:
            Maximum preview length.

    Returns:
        Short preview string.
    """

    if not text:
        return ""

    if len(text) <= max_chars:
        return text

    return text[:max_chars].rstrip() + "..."