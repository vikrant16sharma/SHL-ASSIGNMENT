"""Simple logging configuration used across the application.

This module centralizes basic logging setup so the rest of the app can import
and use a configured logger. In production you might replace this with
structured loggers (e.g., structlog) or an observability SDK.

Why a central logger?
- Ensures consistent formatting across modules
- Makes it easy to redirect logs to external sinks
- Avoids duplicating setup code

Interview tips:
- Keep logging initialization in one place to simplify testing and debug.
"""
from logging import StreamHandler, Formatter, getLogger, DEBUG
import logging


def configure_logging(name: str = "shl_agent"):
    """Configure and return a logger instance used by the app.

    The function is idempotent — calling it multiple times won't attach
    duplicate handlers.
    """
    logger = getLogger(name)
    if not logger.handlers:
        handler = StreamHandler()
        fmt = "%(asctime)s %(levelname)s %(name)s %(message)s"
        handler.setFormatter(Formatter(fmt))
        logger.addHandler(handler)
    logger.setLevel(DEBUG)

    # Keep uvicorn and starlette logs aligned with the app logger handlers
    uvicorn_loggers = ["uvicorn", "uvicorn.error", "uvicorn.access"]
    for name in uvicorn_loggers:
        ul = getLogger(name)
        if not ul.handlers:
            ul.addHandler(StreamHandler())
        ul.setLevel(DEBUG)

    return logger
