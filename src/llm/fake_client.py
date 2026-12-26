"""Offline test double that returns scripted responses from a queue."""

from __future__ import annotations

from ..errors import LLMError


class FakeLLMClient:
    """Serves canned responses in order; records every request it receives.

    Used by tests and the offline demo. When the queue is empty, it raises
    a clear error so tests fail loudly rather than with an IndexError.
    """

    def __init__(self, responses: list[str] | None = None) -> None:
        self._responses: list[str] = list(responses or [])
        self.calls: list[tuple[str, str, float | None]] = []

    def chat(
        self,
        system: str,
        user: str,
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        self.calls.append((system, user, temperature))
        if not self._responses:
            raise LLMError("FakeLLMClient has no more scripted responses", status_code=0)
        return self._responses.pop(0)
