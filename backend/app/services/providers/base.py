"""
Conclave AI Provider Base Class
"""
from abc import ABC, abstractmethod
from typing import AsyncGenerator, List, Optional

class AIProvider(ABC):
    """Abstract base class for all AI cloud providers."""

    @property
    @abstractmethod
    def id(self) -> str:
        """Provider ID (e.g., 'openai')."""
        pass

    @property
    @abstractmethod
    def name(self) -> str:
        """Display name (e.g., 'OpenAI')."""
        pass

    @abstractmethod
    def is_configured(self) -> bool:
        """Check if the provider has the necessary API keys configured."""
        pass

    @abstractmethod
    async def test_connection(self) -> bool:
        """Test if the configured API key is valid."""
        pass

    @abstractmethod
    async def list_models(self) -> List[str]:
        """Return a list of available model names."""
        pass

    @abstractmethod
    async def chat(self, messages: List[dict], model: str, temperature: float = 0.7) -> str:
        """Send a chat completion request and return the full response."""
        pass

    @abstractmethod
    async def chat_stream(self, messages: List[dict], model: str, temperature: float = 0.7) -> AsyncGenerator[str, None]:
        """Stream a chat completion response."""
        pass
