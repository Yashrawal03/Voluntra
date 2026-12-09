"""
Google Gemini AI Provider — Phase 10.1.

Implements BaseAIProvider for Google Gemini API via httpx async client with
strict timeout and error sanitization.
"""

import httpx
import structlog
from fastapi import HTTPException, status

from app.core.config import settings
from app.services.ai.base import BaseAIProvider

logger = structlog.get_logger(__name__)


class GeminiProvider(BaseAIProvider):
    """Google Gemini AI Provider implementation."""

    def __init__(self, api_key: str | None = None, model: str | None = None, timeout: float | None = None) -> None:
        self.api_key = api_key or settings.AI_API_KEY or settings.GEMINI_API_KEY
        self.model = model or settings.AI_MODEL or settings.GEMINI_MODEL or "gemini-1.5-flash"
        self.timeout = timeout or settings.AI_TIMEOUT or 10.0

    async def generate_text(self, prompt: str) -> str:
        """Query Google Gemini REST API to generate text."""
        if not self.api_key:
            logger.error("gemini_missing_api_key")
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI provider service is currently unavailable.",
            )

        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        payload = {
            "contents": [
                {
                    "parts": [{"text": prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.7,
                "maxOutputTokens": 500,
            },
        }

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                response = await client.post(url, json=payload)

            if response.status_code != 200:
                logger.error("gemini_api_error_status", status_code=response.status_code)
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="AI provider service encountered an error.",
                )

            data = response.json()
            candidates = data.get("candidates", [])
            if not candidates:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="AI provider returned an empty response.",
                )

            parts = candidates[0].get("content", {}).get("parts", [])
            text = "".join(p.get("text", "") for p in parts).strip()

            if not text:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail="AI provider returned an empty response.",
                )

            return text

        except httpx.TimeoutException:
            logger.error("gemini_timeout", timeout=self.timeout)
            raise HTTPException(
                status_code=status.HTTP_504_GATEWAY_TIMEOUT,
                detail="AI provider request timed out. Please try again.",
            ) from None
        except httpx.RequestError as exc:
            logger.error("gemini_network_error", error=str(exc))
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="AI provider network error or service unavailable.",
            ) from exc
