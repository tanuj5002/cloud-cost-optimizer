"""Hugging Face Inference API client with transient-retry handling."""

from __future__ import annotations

import time

from huggingface_hub import InferenceClient

from ..config import Settings
from ..errors import LLMError

# Statuses worth retrying (server hiccups, rate limits). None = network/timeout.
_TRANSIENT = {None, 408, 429, 500, 502, 503, 504}


def _status_code(exc: BaseException) -> int | None:
    """Best-effort HTTP status extraction from an exception (None if unknown)."""
    response = getattr(exc, "response", None)
    if response is not None and hasattr(response, "status_code"):
        return response.status_code
    return None


class HuggingFaceClient:
    """Chat client backed by ``huggingface_hub.InferenceClient``."""

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = InferenceClient(
            model=settings.llm_model, token=settings.hf_api_token
        )

    def chat(
        self,
        system: str,
        user: str,
        *,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        temp = temperature if temperature is not None else self._settings.llm_temperature
        tokens = max_tokens if max_tokens is not None else self._settings.llm_max_tokens
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ]

        last: BaseException | None = None
        last_status: int | None = None
        for attempt in range(self._settings.http_max_retries):
            try:
                out = self._client.chat_completion(
                    messages, max_tokens=tokens, temperature=temp, stream=False
                )
                return out.choices[0].message.content
            except Exception as exc:  # noqa: BLE001 - normalized into LLMError below
                last = exc
                last_status = _status_code(exc)
                if last_status not in _TRANSIENT:
                    break
                time.sleep(2 ** attempt)

        raise LLMError(
            f"Hugging Face request failed: {last}", status_code=last_status
        ) from last
