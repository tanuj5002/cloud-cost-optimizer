"""OpenAI-compatible chat client (any /chat/completions endpoint)."""

from __future__ import annotations

import time

import requests

from ..config import Settings
from ..errors import LLMError

_TRANSIENT = {408, 429, 500, 502, 503, 504}


class OpenAICompatibleClient:
    """Chat client for OpenAI, Azure OpenAI, or any compatible endpoint."""

    def __init__(self, settings: Settings, *,
                 base_url: str | None = None, api_key: str | None = None,
                 extra_headers: dict[str, str] | None = None) -> None:
        self._settings = settings
        # Allow a caller (e.g. the OpenCode provider) to override endpoint/key.
        self._base_url = base_url or settings.openai_base_url
        self._api_key = api_key or settings.openai_api_key
        self._extra_headers = extra_headers or {}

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
        url = self._base_url.rstrip("/") + "/chat/completions"
        headers = {"Authorization": f"Bearer {self._api_key}", **self._extra_headers}
        payload = {
            "model": self._settings.llm_model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "temperature": temp,
            "max_tokens": tokens,
        }

        last_status: int | None = None
        last: BaseException | None = None
        last_body: str = ""
        for attempt in range(self._settings.http_max_retries):
            try:
                resp = requests.post(url, headers=headers, json=payload,
                                     timeout=self._settings.llm_timeout_seconds)
                if resp.status_code >= 400:
                    last_status = resp.status_code
                    last_body = resp.text[:500]
                    if last_status not in _TRANSIENT:
                        break
                    time.sleep(2 ** attempt)
                    continue
                return resp.json()["choices"][0]["message"]["content"]
            except (requests.Timeout, requests.ConnectionError) as exc:
                last = exc
                last_status = None
                time.sleep(2 ** attempt)

        detail = f" (HTTP {last_status})" if last_status else ""
        if last_body:
            detail += f" — {last_body}"
        raise LLMError(
            f"OpenAI-compatible request failed{detail}", status_code=last_status
        ) from last
