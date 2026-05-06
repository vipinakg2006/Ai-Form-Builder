from __future__ import annotations

import logging
import sys
from typing import Any

try:
    import structlog  # type: ignore[import]
    _HAS_STRUCTLOG = True
except ImportError:
    _HAS_STRUCTLOG = False


def configure_logging(debug: bool = False) -> None:
    level = logging.DEBUG if debug else logging.INFO

    if _HAS_STRUCTLOG:
        structlog.configure(
            wrapper_class=structlog.make_filtering_bound_logger(level),
            processors=[
                structlog.contextvars.merge_contextvars,
                structlog.processors.add_log_level,
                structlog.processors.TimeStamper(fmt="iso"),
                structlog.dev.ConsoleRenderer() if debug else structlog.processors.JSONRenderer(),
            ],
            logger_factory=structlog.PrintLoggerFactory(sys.stdout),
        )
    else:
        fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s" if debug else '{"time":"%(asctime)s","level":"%(levelname)s","logger":"%(name)s","message":"%(message)s"}'
        logging.basicConfig(level=level, format=fmt, stream=sys.stdout)

    # Silence noisy third-party loggers
    for noisy in ("httpx", "httpcore", "openai", "anthropic"):
        logging.getLogger(noisy).setLevel(logging.WARNING)