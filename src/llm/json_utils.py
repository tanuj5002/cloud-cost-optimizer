"""Robust JSON extraction from free-form model responses."""

from __future__ import annotations

import json
from typing import Any

from ..errors import JSONExtractionError


def _find_json(text: str) -> Any:
    """Return the first parseable JSON object/array in *text*, else None."""
    try:
        return json.loads(text)
    except (ValueError, TypeError):
        pass

    start = None
    for i, ch in enumerate(text):
        if ch in "[{":
            start = i
            break
    if start is None:
        return None

    stack: list[str] = []
    in_str = False
    escaped = False
    for i in range(start, len(text)):
        ch = text[i]
        if in_str:
            if escaped:
                escaped = False
            elif ch == "\\":
                escaped = True
            elif ch == '"':
                in_str = False
            continue
        if ch == '"':
            in_str = True
        elif ch in "[{":
            stack.append(ch)
        elif ch in "]}":
            if not stack:
                break
            stack.pop()
            if not stack:
                try:
                    return json.loads(text[start:i + 1])
                except (ValueError, TypeError):
                    break
    return None


def extract_json(text: str) -> Any:
    """Extract and parse a JSON object/array from a model's raw response.

    Raises :class:`JSONExtractionError` with a truncated snippet for retry
    feedback if nothing parseable is found.
    """
    data = _find_json(text)
    if data is None:
        snippet = text.strip()[:300]
        raise JSONExtractionError("No valid JSON found in response", snippet=snippet)
    return data
