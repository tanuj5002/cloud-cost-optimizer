"""The LLM client contract shared by all providers and test doubles."""

from __future__ import annotations

from typing import Protocol


class LLMClient(Protocol):
    """Anything with a ``chat`` method can back the pipeline.

    Implementations retry *transient transport* failures internally and raise
    :class:`~src.errors.LLMError` on failure. They know nothing about JSON,
    schemas, or prompt escalation — that lives in ``retry.py``.
    """

    def chat(
        self,
        system: str,
        user: str,
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        """Return the model's raw text completion for one exchange."""
        ...
