"""Single, consistently-formatted logger for the whole framework.

Using one factory means every page object, API client, and fixture emits logs in the
same structured shape, which keeps CI output and local debugging readable.
"""

from __future__ import annotations

import logging
import os
import sys

_CONFIGURED = False
_LOG_FORMAT = "%(asctime)s | %(levelname)-7s | %(name)-22s | %(message)s"
_DATE_FORMAT = "%H:%M:%S"


def _configure_root() -> None:
    global _CONFIGURED
    if _CONFIGURED:
        return

    level_name = os.getenv("LOG_LEVEL", "INFO").upper()
    level = getattr(logging, level_name, logging.INFO)

    handler = logging.StreamHandler(stream=sys.stdout)
    handler.setFormatter(logging.Formatter(fmt=_LOG_FORMAT, datefmt=_DATE_FORMAT))

    root = logging.getLogger("sentinelqa")
    root.setLevel(level)
    root.handlers.clear()
    root.addHandler(handler)
    root.propagate = False

    _CONFIGURED = True


def get_logger(name: str) -> logging.Logger:
    """Return a namespaced child logger of the ``sentinelqa`` root logger."""
    _configure_root()
    return logging.getLogger(f"sentinelqa.{name}")
