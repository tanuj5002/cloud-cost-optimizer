"""Schema-retry engine: prompt the LLM until its JSON parses and validates."""

from __future__ import annotations

import time
from typing import Any, Callable

from ..errors import JSONExtractionError, SchemaValidationError, SemanticValidationError, StageError
from ..validation import validate_schema
from .base import LLMClient
from .json_utils import extract_json
from .prompts import retry_prompt

Normalizer = Callable[[Any], Any]
SemanticCheck = Callable[[Any], list[str]]


def generate_validated_json(
    client: LLMClient,
    *,
    system_prompt: str,
    user_prompt: str,
    schema: dict,
    stage: str,
    normalizer: Normalizer | None = None,
    semantic_check: SemanticCheck | None = None,
    max_attempts: int = 3,
) -> tuple[Any, dict]:
    """Call the LLM until it returns JSON that parses and validates.

    On each failure the prompt is re-sent with stricter instructions and the
    concrete error list. Raises :class:`StageError` after ``max_attempts``.
    Returns ``(data, run_meta)`` where run_meta records attempts and latency.
    """
    started = time.time()
    last_snippet = ""

    for attempt in range(1, max_attempts + 1):
        errors: list[str] = []
        raw = client.chat(
            system_prompt,
            user_prompt,
            temperature=_temperature_for(attempt),
        )
        try:
            data = extract_json(raw)
        except JSONExtractionError as exc:
            last_snippet = exc.snippet
            errors = [f"response was not valid JSON: {exc.message}"]
        else:
            if normalizer is not None:
                try:
                    data = normalizer(data)
                except (TypeError, ValueError, KeyError) as exc:
                    errors = [f"normalization failed: {exc}"]
            if not errors:
                errors = validate_schema(data, schema)
                if errors:
                    errors = ["schema violation: " + e for e in errors]
            if not errors and semantic_check is not None:
                errors = semantic_check(data)

        if not errors:
            return data, {"attempts": attempt, "seconds": round(time.time() - started, 2)}

        user_prompt = retry_prompt(user_prompt, errors, schema, attempt)

    raise StageError(stage, errors, max_attempts, snippet=last_snippet)


def _temperature_for(attempt: int) -> float:
    """Cooler temperature on each retry for more stable JSON (0.3 -> 0.1)."""
    return max(0.1, 0.4 - 0.1 * attempt)
