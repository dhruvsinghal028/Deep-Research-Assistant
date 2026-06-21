"""
Logging utility functions.

Provides a simple shared logger setup for the project.
"""

import logging


def get_logger(name: str) -> logging.Logger:
    """
    Return a configured logger.

    Args:
        name:
            Logger name, usually __name__.

    Returns:
        logging.Logger instance.
    """

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    )

    return logging.getLogger(name)