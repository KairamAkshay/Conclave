"""
Smart Model Router
Routes inference requests across local (Ollama) and cloud providers.
"""
import logging
import time
from typing import AsyncGenerator, List, Optional, Tuple

from app.services.router.client import InferenceClient, ChatMessage, ChatResponse
from app.services.ollama_client import OllamaClient, ollama_client
from app.services.providers.registry import provider_registry
from app.core.config import settings

logger = logging.getLogger(__name__)

class SmartRouter(InferenceClient):
    """
    Implements InferenceClient by dynamically routing requests
    to the best available provider based on user settings and task type.
    """
    
    def __init__(self, ollama: Optional[OllamaClient] = None):
        self.ollama = ollama or ollama_client
        # For phase 8/9, we use the hardcoded memory pref from settings API module.
        # In the future, this would be read from the DB per request/user.
        import app.api.v1.endpoints.settings as settings_api
        self.preference = settings_api._IN_MEMORY_PREF

    async def _get_best_cloud_provider(self) -> Optional[Tuple[str, str]]:
        """Return the best configured cloud provider and model."""
        configured = provider_registry.get_configured()
        if not configured:
            return None
            
        # Preference order for cloud: Anthropic > OpenAI > Google > OpenRouter
        order = ["anthropic", "openai", "google", "openrouter"]
        for pid in order:
            p = provider_registry.get(pid)
            if p and p.is_configured():
                models = await p.list_models()
                if models:
                    return (pid, models[0]) # just pick the first recommended model
                    
        # Fallback to whatever is first
        p = configured[0]
        models = await p.list_models()
        return (p.id, models[0] if models else "")

    async def _route_request(self, task_type: str) -> str:
        """
        Determine which provider to route to.
        Returns the provider_id ('ollama', 'openai', etc.) and sets self._current_model.
        """
        cloud_info = await self._get_best_cloud_provider()
        
        if self.preference == "cloud" and cloud_info:
            self._current_model = cloud_info[1]
            return cloud_info[0]
            
        if self.preference == "hybrid" and cloud_info:
            # Route complex reasoning tasks to cloud, simple ones to local
            if task_type in ["judge", "devils_advocate", "complex_reasoning"]:
                self._current_model = cloud_info[1]
                return cloud_info[0]
                
        # Default / Local / Hybrid fallback
        self._current_model = None # Let Ollama use whatever the user selected
        return "ollama"

    def _convert_messages(self, messages: List[ChatMessage]) -> List[dict]:
        return [{"role": m.role, "content": m.content} for m in messages]

    async def chat(
        self,
        model: str,
        messages: List[ChatMessage],
        temperature: float = 0.7,
        **kwargs
    ) -> ChatResponse:
        
        # Determine routing logic. 
        # We can extract a hint about the task type from kwargs, or fallback to 'general'
        task_type = kwargs.pop("task_type", "general")
        provider_id = await self._route_request(task_type)
        
        if provider_id == "ollama":
            return await self.ollama.chat(model, messages, temperature=temperature)
            
        # It's a cloud provider
        provider = provider_registry.get(provider_id)
        if not provider:
            raise Exception(f"Provider {provider_id} not found")
            
        start_time = time.perf_counter()
        target_model = self._current_model or model
        
        # Convert ChatMessage objects to dicts for the provider
        dict_messages = self._convert_messages(messages)
        
        content = await provider.chat(dict_messages, target_model, temperature=temperature)
        duration = int((time.perf_counter() - start_time) * 1_000_000_000) # ns
        
        return ChatResponse(
            model=f"{provider_id}/{target_model}",
            message=ChatMessage(role="assistant", content=content),
            total_duration=duration,
        )

    async def generate(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ) -> str:
        
        task_type = kwargs.pop("task_type", "general")
        provider_id = await self._route_request(task_type)
        
        if provider_id == "ollama":
            return await self.ollama.generate(model, prompt, system=system, temperature=temperature)
            
        provider = provider_registry.get(provider_id)
        if not provider:
            raise Exception(f"Provider {provider_id} not found")
            
        target_model = self._current_model or model
        
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        return await provider.chat(messages, target_model, temperature=temperature)

    async def generate_stream(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        
        task_type = kwargs.pop("task_type", "general")
        provider_id = await self._route_request(task_type)
        
        if provider_id == "ollama":
            async for chunk in self.ollama.generate_stream(model, prompt, system=system, temperature=temperature):
                yield chunk
            return
            
        provider = provider_registry.get(provider_id)
        if not provider:
            raise Exception(f"Provider {provider_id} not found")
            
        target_model = self._current_model or model
        
        messages = []
        if system:
            messages.append({"role": "system", "content": system})
        messages.append({"role": "user", "content": prompt})
        
        async for chunk in provider.chat_stream(messages, target_model, temperature=temperature):
            yield chunk
