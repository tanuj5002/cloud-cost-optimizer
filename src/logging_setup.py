"""
Two channels: console (INFO and up) and a rotating file (DEBUG and up).
- Redact secrets (API tokens) from every log message before it is emitted.
"""

from __future__ import annotations

import logging
import logging.handlers
import re
from pathlib import Path
LOGGER_NAME = "cost_optimizer"

DEFAULT_LOG_FILE = Path("logs") / "cost_optimizer.log"

_MAX_BYTES = 1_000_000
_BACKUP_COUNT = 3

_FORMAT = "%(asctime)s %(levelname)-8s %(name)s: %(message)s"

_SECRET_PATTERNS = (
    re.compile(r"(hf_[A-Za-z0-9_-]+)"),
    re.compile(r"(sk-[A-Za-z0-9_-]+)"),
)

_REDACTED = "<redacted>"


def _redact(text: str) -> str:
    for pattern in _SECRET_PATTERNS:
        text = pattern.sub(_REDACTED, text)
    return text


class _SecretsFilter(logging.Filter):

    def filter(self, record: logging.LogRecord) -> bool:
        if isinstance(record.msg, str):
            record.msg = _redact(record.msg)
        return True


def setup_logging(log_file: Path | str = DEFAULT_LOG_FILE) -> None:
    logger = logging.getLogger(LOGGER_NAME)

    # Idempotency guard
    if logger.handlers:
        return

    logger.setLevel(logging.DEBUG)  
    path = Path(log_file)
    path.parent.mkdir(parents=True, exist_ok=True)

    formatter = logging.Formatter(_FORMAT)
    secrets_filter = _SecretsFilter()

    console = logging.StreamHandler()
    console.setLevel(logging.INFO)
    console.setFormatter(formatter)
    console.addFilter(secrets_filter)

    file_handler = logging.handlers.RotatingFileHandler(
        path,
        maxBytes=_MAX_BYTES,
        backupCount=_BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(formatter)
    file_handler.addFilter(secrets_filter)

    logger.addHandler(console)
    logger.addHandler(file_handler)

    # Keep noisy third-party libraries out of clean log file.
    logging.getLogger("huggingface_hub").setLevel(logging.WARNING)
    logging.getLogger("urllib3").setLevel(logging.WARNING)


def get_logger(name: str | None = None) -> logging.Logger:
    if name:
        return logging.getLogger(f"{LOGGER_NAME}.{name}")
    return logging.getLogger(LOGGER_NAME)
