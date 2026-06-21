"""
ID utility functions.

Used for generating lightweight IDs for:
- sources
- evidence items
- reports
- local sessions
- future database records
"""

from uuid import uuid4


def generate_id(prefix: str) -> str:
    """
    Generate a short unique ID with a prefix.

    Args:
        prefix:
            Prefix that identifies the type of object.

    Returns:
        A short unique ID string.

    Examples:
        generate_id("S") -> "S_a1b2c3d4"
        generate_id("E") -> "E_9f8e7d6c"
        generate_id("report") -> "report_ab12cd34"
    """

    clean_prefix = prefix.strip() if prefix else "id"

    return f"{clean_prefix}_{uuid4().hex[:8]}"