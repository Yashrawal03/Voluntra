"""
Abstract Base AI Provider — Phase 10.1.

Defines the pluggable interface for AI providers (Gemini, OpenAI, Mock, etc.).
"""

from abc import ABC, abstractmethod


class BaseAIProvider(ABC):
    """Abstract base class for all AI text generation providers."""

    @abstractmethod
    async def generate_text(self, prompt: str) -> str:
        """Generate text from a prompt string.

        Raises:
            HTTPException or ProviderError on timeout, API failure, or empty response.
        """
        pass
