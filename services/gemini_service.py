"""Resilient Google Gemini API wrapper.

Key design goals:
- Agents never talk to the SDK directly.
- JSON calls use a schema and compact prompts.
- Transient failures and truncated outputs are retried.
- Callers may provide a deterministic fallback, so the UI does not crash.
- Token usage is logged for later optimization.
"""

from __future__ import annotations

import copy
import json
import logging
import os
import random
import re
import time
from dataclasses import dataclass
from typing import Any, Dict, Optional

from dotenv import load_dotenv

try:
    from google import genai
    from google.genai import types
except ImportError:  # pragma: no cover - handled as an unavailable service
    genai = None  # type: ignore[assignment]
    types = None  # type: ignore[assignment]

load_dotenv(override=True)
logger = logging.getLogger(__name__)


class GeminiServiceError(RuntimeError):
    """Base error raised by the Gemini service."""


class GeminiJSONError(GeminiServiceError):
    """Raised when Gemini does not return a complete JSON object."""


@dataclass(frozen=True)
class GeminiUsage:
    prompt_tokens: int = 0
    output_tokens: int = 0
    total_tokens: int = 0
    finish_reason: str = ""


class GeminiService:
    """Small production-oriented wrapper around ``google-genai``.

    Set ``GEMINI_MODEL`` in ``.env`` to override the default model.
    Check Google AI Studio for the exact model name available on your account.
    """

    # Fallback used only when GEMINI_MODEL env var is absent.
    # Override this via GEMINI_MODEL in .env (see .env.example).
    # Available models (July 2026): gemini-3.5-flash, gemini-3.6-flash, gemini-3.5-flash-lite
    DEFAULT_MODEL = "gemini-3.5-flash"

    def __init__(self, api_key: Optional[str] = None, model: Optional[str] = None) -> None:
        self.api_key = api_key or os.getenv("GEMINI_API_KEY", "").strip()
        self.model = model or os.getenv("GEMINI_MODEL", self.DEFAULT_MODEL).strip()
        self.max_retries = max(1, int(os.getenv("GEMINI_MAX_RETRIES", "3")))
        self.timeout_seconds = int(os.getenv("GEMINI_TIMEOUT_SECONDS", "120"))
        self.client = None
        self.last_usage = GeminiUsage()

        if self.api_key and genai is not None:
            try:
                self.client = genai.Client(api_key=self.api_key)
            except Exception as exc:  # pragma: no cover - SDK/environment specific
                logger.warning("Gemini client initialization failed: %s", exc)

    @property
    def is_available(self) -> bool:
        return self.client is not None

    @staticmethod
    def _response_text(response: Any) -> str:
        text = getattr(response, "text", None)
        return str(text).strip() if text is not None else ""

    @staticmethod
    def _finish_reason(response: Any) -> str:
        try:
            return str(response.candidates[0].finish_reason).upper()
        except (AttributeError, IndexError, TypeError):
            return ""

    @staticmethod
    def _usage(response: Any) -> GeminiUsage:
        metadata = getattr(response, "usage_metadata", None)
        if metadata is None:
            return GeminiUsage(finish_reason=GeminiService._finish_reason(response))
        return GeminiUsage(
            prompt_tokens=int(getattr(metadata, "prompt_token_count", 0) or 0),
            output_tokens=int(getattr(metadata, "candidates_token_count", 0) or 0),
            total_tokens=int(getattr(metadata, "total_token_count", 0) or 0),
            finish_reason=GeminiService._finish_reason(response),
        )

    @staticmethod
    def _extract_json(text: str) -> Dict[str, Any]:
        if not text or not text.strip():
            raise GeminiJSONError("Gemini returned an empty response.")

        cleaned = text.strip()
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
        cleaned = re.sub(r"\s*```$", "", cleaned)

        candidates = [cleaned]
        first_brace = cleaned.find("{")
        last_brace = cleaned.rfind("}")
        if first_brace >= 0 and last_brace > first_brace:
            candidates.append(cleaned[first_brace : last_brace + 1])

        last_error: Exception | None = None
        for candidate in candidates:
            try:
                parsed: Any = json.loads(candidate)
                if isinstance(parsed, str):
                    parsed = json.loads(parsed)
                if not isinstance(parsed, dict):
                    raise GeminiJSONError("Gemini JSON response must be an object.")
                return parsed
            except (json.JSONDecodeError, TypeError, GeminiJSONError) as exc:
                last_error = exc

        raise GeminiJSONError(f"Gemini returned invalid or incomplete JSON: {last_error}")

    @staticmethod
    def _is_retryable(exc: Exception) -> bool:
        message = str(exc).casefold()
        markers = (
            "429",
            "resource_exhausted",
            "rate limit",
            "quota",
            "503",
            "unavailable",
            "timeout",
            "timed out",
            "temporarily",
            "max_tokens",
            "incomplete json",
            "unterminated",
        )
        return isinstance(exc, GeminiJSONError) or any(marker in message for marker in markers)

    def _sleep_before_retry(self, attempt: int) -> None:
        delay = min((2**attempt) + random.uniform(0.0, 0.75), 12.0)
        time.sleep(delay)

    def generate_response(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_output_tokens: int = 800,
        fallback_text: Optional[str] = None,
    ) -> str:
        """Generate concise plain text, returning ``fallback_text`` on failure."""
        if not self.is_available:
            if fallback_text is not None:
                return fallback_text
            raise GeminiServiceError("Gemini is unavailable. Check GEMINI_API_KEY and dependencies.")

        last_error: Exception | None = None
        for attempt in range(self.max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=temperature,
                        max_output_tokens=max_output_tokens,
                    ),
                )
                self.last_usage = self._usage(response)
                text = self._response_text(response)
                if not text:
                    raise GeminiServiceError("Gemini returned an empty response.")
                logger.info("Gemini text usage: %s", self.last_usage)
                return text
            except Exception as exc:  # SDK exception classes vary by version
                last_error = exc
                logger.warning("Gemini text attempt %s failed: %s", attempt + 1, exc)
                if attempt + 1 < self.max_retries and self._is_retryable(exc):
                    self._sleep_before_retry(attempt)
                    continue
                break

        if fallback_text is not None:
            return fallback_text
        raise GeminiServiceError(f"Gemini text generation failed: {last_error}") from last_error

    def generate_json_response(
        self,
        system_prompt: str,
        user_prompt: str,
        response_schema: Dict[str, Any],
        temperature: float = 0.0,
        max_output_tokens: int = 2048,
        fallback: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Generate a schema-constrained JSON object with retry and fallback."""
        if not self.is_available:
            if fallback is not None:
                result = copy.deepcopy(fallback)
                result.setdefault("_meta", {})["generation_source"] = "fallback_no_api"
                return result
            raise GeminiServiceError("Gemini is unavailable. Check GEMINI_API_KEY and dependencies.")

        last_error: Exception | None = None
        for attempt in range(self.max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model,
                    contents=user_prompt,
                    config=types.GenerateContentConfig(
                        system_instruction=system_prompt,
                        temperature=temperature,
                        max_output_tokens=max_output_tokens,
                        response_mime_type="application/json",
                        response_schema=response_schema,
                    ),
                )
                self.last_usage = self._usage(response)
                finish_reason = self.last_usage.finish_reason
                if "MAX_TOKENS" in finish_reason:
                    raise GeminiJSONError("Gemini response was truncated with MAX_TOKENS.")
                parsed = self._extract_json(self._response_text(response))
                parsed.setdefault("_meta", {})
                parsed["_meta"].update(
                    {
                        "generation_source": "gemini",
                        "model": self.model,
                        "prompt_tokens": self.last_usage.prompt_tokens,
                        "output_tokens": self.last_usage.output_tokens,
                        "total_tokens": self.last_usage.total_tokens,
                        "finish_reason": finish_reason,
                    }
                )
                logger.info("Gemini JSON usage: %s", self.last_usage)
                return parsed
            except Exception as exc:
                last_error = exc
                logger.warning("Gemini JSON attempt %s failed: %s", attempt + 1, exc)
                if attempt + 1 < self.max_retries and self._is_retryable(exc):
                    self._sleep_before_retry(attempt)
                    continue
                break

        if fallback is not None:
            result = copy.deepcopy(fallback)
            result.setdefault("_meta", {})
            result["_meta"].update(
                {
                    "generation_source": "fallback_after_error",
                    "model": self.model,
                    "warning": str(last_error),
                }
            )
            return result

        raise GeminiServiceError(f"Gemini JSON generation failed: {last_error}") from last_error
