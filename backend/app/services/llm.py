import logging

import httpx

from app.core.config import Settings

logger = logging.getLogger(__name__)


class LlmClient:
    """Thin Anthropic Messages API client. Disabled (returns None) when no API key is configured."""

    def __init__(self, settings: Settings) -> None:
        self._url = settings.anthropic_api_url
        self._key = settings.anthropic_api_key
        self._model = settings.anthropic_model

    @property
    def enabled(self) -> bool:
        return bool(self._key)

    def complete(self, system_prompt: str, user_message: str) -> str | None:
        if not self.enabled:
            return None
        body = {
            "model": self._model,
            "max_tokens": 600,
            "system": system_prompt,
            "messages": [{"role": "user", "content": user_message}],
        }
        headers = {"x-api-key": self._key, "anthropic-version": "2023-06-01"}
        try:
            response = httpx.post(
                self._url, json=body, headers=headers, timeout=httpx.Timeout(30.0, connect=10.0)
            )
            response.raise_for_status()
        except httpx.HTTPError as exc:
            logger.warning("LLM call failed, using built-in assistant: %s", exc)
            return None
        blocks = response.json().get("content", [])
        text = "".join(b.get("text", "") for b in blocks if b.get("type") == "text").strip()
        return text or None
