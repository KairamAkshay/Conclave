"""
AI Provider Registry
Manages discovery and routing across local (Ollama) and cloud providers.
"""
from typing import Dict, List, Optional
import logging

from app.services.providers.base import AIProvider
from app.services.providers.openai_provider import OpenAIProvider
from app.services.providers.anthropic_provider import AnthropicProvider
from app.services.providers.google_provider import GoogleProvider
from app.services.providers.openrouter_provider import OpenRouterProvider
# Local Ollama is handled separately via OllamaClient for now, 
# but in a future iteration, we could wrap it in AIProvider too.

logger = logging.getLogger(__name__)

class ProviderRegistry:
    def __init__(self):
        self._providers: Dict[str, AIProvider] = {}
        self._register_default_providers()

    def _register_default_providers(self):
        self.register(OpenAIProvider())
        self.register(AnthropicProvider())
        self.register(GoogleProvider())
        self.register(OpenRouterProvider())

    def register(self, provider: AIProvider):
        self._providers[provider.id] = provider

    def get(self, provider_id: str) -> Optional[AIProvider]:
        return self._providers.get(provider_id)

    def get_all(self) -> List[AIProvider]:
        return list(self._providers.values())
        
    def get_configured(self) -> List[AIProvider]:
        return [p for p in self._providers.values() if p.is_configured()]

provider_registry = ProviderRegistry()
