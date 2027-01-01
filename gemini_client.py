"""Gemini API integration layer using the official google-genai SDK."""

from __future__ import annotations

from typing import Any, Dict, Optional

from google import genai

from config import (
    DEFAULT_MODEL,
    REQUEST_TIMEOUT_MS,
    THINKING_LEVEL,
    get_api_key,
    get_model_name,
)
from prompts import INTERVIEWER_SYSTEM_INSTRUCTION
from utils import extract_json_object


class GeminiServiceError(Exception):
    """Application-friendly exception raised when a Gemini API call fails."""

    def __init__(self, message: str, code: str = "unexpected") -> None:
        super().__init__(message)
        self.user_message = message
        self.code = code


def classify_gemini_error(exc: Exception) -> GeminiServiceError:
    """Convert raw SDK, HTTP, network, or parsing exceptions into clear messages."""
    if isinstance(exc, GeminiServiceError):
        return exc

    raw_msg = str(exc) or exc.__class__.__name__
    lower_msg = raw_msg.lower()
    status_code = getattr(exc, "status_code", None) or getattr(exc, "code", None)

    if status_code in (401, 403) or any(
        token in lower_msg
        for token in (
            "api_key_invalid",
            "api key not valid",
            "invalid api key",
            "permission_denied",
            "unauthorized",
            "authentication",
        )
    ):
        return GeminiServiceError(
            "Authentication failed. Please check that your `GEMINI_API_KEY` is valid "
            "and has access to the Gemini API.",
            code="auth_error",
        )

    if status_code == 429 or any(
        token in lower_msg
        for token in ("resource_exhausted", "quota", "rate limit", "too many requests", "429")
    ):
        return GeminiServiceError(
            "API rate limit or quota exceeded. Please wait a moment and try again, "
            "or check your Google AI Studio usage limits.",
            code="quota_exceeded",
        )

    if any(
        token in lower_msg
        for token in (
            "timeout",
            "timed out",
            "connection",
            "connecterror",
            "network",
            "temporary failure",
            "name resolution",
            "unreachable",
            "ssl",
            "readerror",
        )
    ):
        return GeminiServiceError(
            "Could not reach the Gemini API due to a network or timeout issue. "
            "Check your internet connection and click Retry.",
            code="network_error",
        )

    if status_code == 404 or "not found" in lower_msg or "unknown model" in lower_msg:
        return GeminiServiceError(
            "The configured Gemini model could not be found. Check `GEMINI_MODEL` in your "
            f"environment (recommended: `{DEFAULT_MODEL}`).",
            code="model_error",
        )

    if status_code in (500, 502, 503, 504) or any(
        token in lower_msg for token in ("unavailable", "overloaded", "internal error", "503")
    ):
        return GeminiServiceError(
            "The Gemini service is temporarily unavailable. Please try again in a few seconds.",
            code="service_unavailable",
        )

    if isinstance(exc, ValueError):
        return GeminiServiceError(
            f"Received an invalid response format from Gemini ({exc}). Please try again.",
            code="invalid_response",
        )

    return GeminiServiceError(
        "An unexpected error occurred while communicating with Gemini. Please try again.",
        code="unexpected",
    )


class GeminiService:
    """Thin, beginner-friendly wrapper around the official google-genai client."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        client: Optional[Any] = None,
    ) -> None:
        self.api_key = (api_key if api_key is not None else get_api_key()).strip()
        self.model = (model if model is not None else get_model_name()).strip() or DEFAULT_MODEL
        self._client = client

    def _get_client(self) -> Any:
        if self._client is not None:
            return self._client

        if not self.api_key:
            raise GeminiServiceError(
                "Gemini API key is missing. Set `GEMINI_API_KEY` in a `.env` file, "
                "your shell environment, or `.streamlit/secrets.toml` to enable AI features.",
                code="missing_key",
            )

        self._client = genai.Client(
            api_key=self.api_key,
            http_options={"timeout": REQUEST_TIMEOUT_MS},
        )
        return self._client

    def generate_text(
        self,
        prompt: str,
        system_instruction: str = INTERVIEWER_SYSTEM_INSTRUCTION,
        store: bool = False,
    ) -> str:
        """Send a prompt via the Interactions API and return output text."""
        client = self._get_client()

        try:
            interaction = client.interactions.create(
                model=self.model,
                input=prompt,
                system_instruction=system_instruction,
                generation_config={"thinking_level": THINKING_LEVEL},
                store=store,
            )
        except Exception as exc:
            raise classify_gemini_error(exc) from exc

        status = getattr(interaction, "status", None)
        if status == "failed":
            raise GeminiServiceError(
                "Gemini could not complete this request. Please try again.",
                code="model_error",
            )

        output_text = getattr(interaction, "output_text", None)
        if not output_text or not str(output_text).strip():
            raise GeminiServiceError(
                "Gemini returned an empty response. Please try again.",
                code="invalid_response",
            )

        return str(output_text).strip()

    def generate_json(
        self,
        prompt: str,
        system_instruction: str = INTERVIEWER_SYSTEM_INSTRUCTION,
    ) -> Dict[str, Any]:
        """Request a structured JSON response from Gemini and parse it safely."""
        raw_text = self.generate_text(
            prompt=prompt,
            system_instruction=system_instruction,
            store=False,
        )
        try:
            return extract_json_object(raw_text)
        except ValueError as exc:
            raise classify_gemini_error(exc) from exc


def get_gemini_service() -> GeminiService:
    """Factory returning a GeminiService configured from env / Streamlit secrets."""
    return GeminiService()
