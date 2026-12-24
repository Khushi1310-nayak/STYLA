"""Provider-agnostic LLM client with automatic fallback.

Free-tier friendly: Gemini first, then Groq and OpenRouter.
Gemini uses its native REST API; the others speak the OpenAI-compatible
chat completions API. If a provider fails (quota, network, bad model),
the next configured provider in the chain is tried.
"""

from __future__ import annotations

import base64
import json
import logging
import re
from dataclasses import dataclass
from typing import Any, Callable

import requests

from styla.config import get_env

logger = logging.getLogger("STYLA.llm")

DEFAULT_TIMEOUT = 30

# After this many consecutive failures a provider is skipped (circuit open)
# for the rest of the process, so one dead free tier doesn't slow every call.
MAX_CONSECUTIVE_FAILURES = 2

GEMINI_BASE_URL = "https://generativelanguage.googleapis.com/v1beta"

OPENAI_COMPATIBLE_BASE_URLS = {
    "groq": "https://api.groq.com/openai/v1",
    "openrouter": "https://openrouter.ai/api/v1",
    # Cloudflare's base URL needs the account id, resolved at call time.
    "cloudflare": "https://api.cloudflare.com/client/v4/accounts/{account_id}/ai/v1",
}

DEFAULT_MODELS = {
    "gemini": "gemini-flash-latest",  # alias - always points at the current Flash model
    "groq": "openai/gpt-oss-120b",
    "openrouter": "nvidia/nemotron-3.5-lightning:free",
    "cloudflare": "@cf/mistralai/mistral-small-3.1-24b-instruct",
}

# Vision-capable stand-ins used by complete_vision() when the provider's text
# model cannot read images. Override per provider with e.g.
# OPENROUTER_VISION_MODEL=... in .env (Groq has no vision model on this
# account, so it keeps its text model and simply fails over).
DEFAULT_VISION_MODELS = {
    "gemini": "gemini-flash-latest",
    "openrouter": "google/gemma-4-31b-it:free",
    "cloudflare": "@cf/mistralai/mistral-small-3.1-24b-instruct",
}

API_KEY_ENV = {
    "gemini": "GEMINI_API_KEY",
    "groq": "GROQ_API_KEY",
    "openrouter": "OPENROUTER_API_KEY",
    "cloudflare": "CLOUDFLARE_API_TOKEN",
}

_JSON_FENCE = re.compile(r"```(?:json)?\s*(.*?)```", re.DOTALL)


class LLMError(RuntimeError):
    """Raised when no provider can produce a usable response."""


@dataclass(frozen=True)
class ProviderConfig:
    name: str
    api_key: str
    model: str


def extract_json(text: str) -> dict[str, Any]:
    """Pull the first JSON object out of an LLM response."""
    match = _JSON_FENCE.search(text)
    if match:
        text = match.group(1)
    start, end = text.find("{"), text.rfind("}")
    if start == -1 or end < start:
        raise LLMError(f"No JSON object found in LLM response: {text[:200]!r}")
    try:
        return json.loads(text[start : end + 1])
    except json.JSONDecodeError as exc:
        raise LLMError(f"Invalid JSON from LLM: {exc}") from exc


class LLMClient:
    """Small multi-provider client used by every LLM-powered agent."""

    def __init__(self, providers: list[ProviderConfig], timeout: int = DEFAULT_TIMEOUT):
        self.providers = providers
        self.timeout = timeout
        self._failure_counts: dict[str, int] = {}

    @classmethod
    def from_env(cls, timeout: int = DEFAULT_TIMEOUT) -> "LLMClient | None":
        """Build a client from the .env / process environment.

        Returns None when no provider key is configured, which lets the
        orchestrator run fully offline.
        """
        order = (get_env("LLM_PROVIDER_ORDER") or "gemini,groq,openrouter").split(",")
        providers: list[ProviderConfig] = []
        for name in (part.strip().lower() for part in order if part.strip()):
            env_key = API_KEY_ENV.get(name)
            if not env_key:
                continue
            api_key = get_env(env_key)
            if not api_key:
                continue
            model = get_env(f"{name.upper()}_MODEL", DEFAULT_MODELS[name])
            providers.append(ProviderConfig(name=name, api_key=api_key, model=model or DEFAULT_MODELS[name]))
        return cls(providers, timeout=timeout) if providers else None

    @property
    def provider_names(self) -> list[str]:
        return [provider.name for provider in self.providers]

    def complete(
        self,
        prompt: str,
        *,
        system: str | None = None,
        temperature: float = 0.4,
        max_tokens: int = 900,
    ) -> str:
        """Send a prompt to the first provider that answers."""
        return self._run_with_fallback(
            lambda provider: self._call(
                provider,
                prompt,
                system=system,
                temperature=temperature,
                max_tokens=max_tokens,
            )
        )

    def complete_json(
        self,
        prompt: str,
        *,
        system: str | None = None,
        temperature: float = 0.2,
        max_tokens: int = 900,
    ) -> dict[str, Any]:
        """Like ``complete`` but parsed and validated as a JSON object."""
        raw = self.complete(
            prompt, system=system, temperature=temperature, max_tokens=max_tokens
        )
        return extract_json(raw)

    def complete_vision(
        self,
        prompt: str,
        image_bytes: bytes,
        mime_type: str = "image/jpeg",
        *,
        system: str | None = None,
        temperature: float = 0.2,
        max_tokens: int = 600,
    ) -> str:
        """Like ``complete`` but sends an image alongside the prompt.

        Vision support depends on the model: providers use a vision-capable
        stand-in (see DEFAULT_VISION_MODELS) so the text model can stay fast
        and cheap. Override any provider with e.g. OPENROUTER_VISION_MODEL.
        """
        def call(provider: ProviderConfig) -> str:
            model = get_env(
                f"{provider.name.upper()}_VISION_MODEL",
                DEFAULT_VISION_MODELS.get(provider.name, provider.model),
            )
            return self._call(
                provider,
                prompt,
                system=system,
                temperature=temperature,
                max_tokens=max_tokens,
                image=(image_bytes, mime_type),
                model=model,
            )

        return self._run_with_fallback(call)

    # -- provider implementations -------------------------------------

    def _run_with_fallback(self, call: Callable[[ProviderConfig], str]) -> str:
        """Try providers in order, skipping ones whose circuit is open."""
        if not self.providers:
            raise LLMError("No LLM providers configured")

        usable = [
            provider
            for provider in self.providers
            if self._failure_counts.get(provider.name, 0) < MAX_CONSECUTIVE_FAILURES
        ]
        if not usable:  # everything is cooling down - give them one more chance
            usable = list(self.providers)
            self._failure_counts.clear()

        errors: list[str] = []
        for provider in usable:
            try:
                result = call(provider)
                self._failure_counts[provider.name] = 0
                return result
            except Exception as exc:  # provider errors must never crash the app
                self._failure_counts[provider.name] = (
                    self._failure_counts.get(provider.name, 0) + 1
                )
                logger.warning("Provider %s failed: %s", provider.name, exc)
                errors.append(f"{provider.name}: {exc}")
        raise LLMError("All LLM providers failed -> " + " | ".join(errors))

    def _call(
        self,
        provider: ProviderConfig,
        prompt: str,
        *,
        system: str | None,
        temperature: float,
        max_tokens: int,
        image: tuple[bytes, str] | None = None,
        model: str | None = None,
    ) -> str:
        if provider.name == "gemini":
            return self._call_gemini(
                provider,
                prompt,
                system=system,
                temperature=temperature,
                max_tokens=max_tokens,
                image=image,
                model=model,
            )
        return self._call_openai_compatible(
            provider,
            prompt,
            system=system,
            temperature=temperature,
            max_tokens=max_tokens,
            image=image,
            model=model,
        )

    def _call_gemini(
        self,
        provider: ProviderConfig,
        prompt: str,
        *,
        system: str | None,
        temperature: float,
        max_tokens: int,
        image: tuple[bytes, str] | None = None,
        model: str | None = None,
    ) -> str:
        url = f"{GEMINI_BASE_URL}/models/{model or provider.model}:generateContent"
        generation_config: dict[str, Any] = {
            "temperature": temperature,
            "maxOutputTokens": max_tokens,
        }
        thinking_budget = get_env("GEMINI_THINKING_BUDGET")
        if thinking_budget is not None:
            generation_config["thinkingConfig"] = {"thinkingBudget": int(thinking_budget)}
        parts: list[dict[str, Any]] = [{"text": prompt}]
        if image:
            image_bytes, mime_type = image
            parts.append(
                {
                    "inline_data": {
                        "mime_type": mime_type,
                        "data": base64.b64encode(image_bytes).decode("ascii"),
                    }
                }
            )
        payload: dict[str, Any] = {
            "contents": [{"role": "user", "parts": parts}],
            "generationConfig": generation_config,
        }
        if system:
            payload["systemInstruction"] = {"parts": [{"text": system}]}
        response = requests.post(
            url,
            json=payload,
            headers={"x-goog-api-key": provider.api_key},
            timeout=self.timeout,
        )
        if response.status_code >= 400:
            raise LLMError(f"Gemini HTTP {response.status_code}: {response.text[:300]}")
        data = response.json()
        try:
            parts = data["candidates"][0]["content"]["parts"]
        except (KeyError, IndexError) as exc:
            raise LLMError(f"Unexpected Gemini response: {str(data)[:300]}") from exc
        text = "".join(part.get("text", "") for part in parts)
        if not text.strip():
            raise LLMError(f"Gemini returned an empty response: {str(data)[:300]}")
        return text

    def _call_openai_compatible(
        self,
        provider: ProviderConfig,
        prompt: str,
        *,
        system: str | None,
        temperature: float,
        max_tokens: int,
        image: tuple[bytes, str] | None = None,
        model: str | None = None,
    ) -> str:
        base_url = OPENAI_COMPATIBLE_BASE_URLS[provider.name]
        if "{account_id}" in base_url:
            account_id = get_env("CLOUDFLARE_ACCOUNT_ID")
            if not account_id:
                raise LLMError("CLOUDFLARE_ACCOUNT_ID is not configured")
            base_url = base_url.format(account_id=account_id)
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        if image:
            image_bytes, mime_type = image
            data_url = (
                f"data:{mime_type};base64,"
                f"{base64.b64encode(image_bytes).decode('ascii')}"
            )
            user_content: Any = [
                {"type": "text", "text": prompt},
                {"type": "image_url", "image_url": {"url": data_url}},
            ]
        else:
            user_content = prompt
        messages.append({"role": "user", "content": user_content})
        response = requests.post(
            f"{base_url}/chat/completions",
            json={
                "model": model or provider.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            },
            headers={"Authorization": f"Bearer {provider.api_key}"},
            timeout=self.timeout,
        )
        if response.status_code >= 400:
            raise LLMError(f"{provider.name} HTTP {response.status_code}: {response.text[:300]}")
        data = response.json()
        try:
            content = data["choices"][0]["message"]["content"] or ""
        except (KeyError, IndexError) as exc:
            raise LLMError(f"Unexpected {provider.name} response: {str(data)[:300]}") from exc
        if not content.strip():
            raise LLMError(f"{provider.name} returned an empty response: {str(data)[:300]}")
        return content
