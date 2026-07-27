"""
OpenRouter Provider implementation
Uses OpenAI compatible API format
"""
import json
import logging
from typing import AsyncGenerator, List, Optional
import httpx

from app.core.config import settings
from app.services.providers.base import AIProvider

logger = logging.getLogger(__name__)

class OpenRouterProvider(AIProvider):
    @property
    def id(self) -> str:
        return "openrouter"

    @property
    def name(self) -> str:
        return "OpenRouter"
        
    def _get_api_key(self) -> Optional[str]:
        return getattr(settings, "OPENROUTER_API_KEY", None)

    def is_configured(self) -> bool:
        return bool(self._get_api_key())

    async def test_connection(self) -> bool:
        api_key = self._get_api_key()
        if not api_key:
            return False
        
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    "https://openrouter.ai/api/v1/models",
                    headers={"Authorization": f"Bearer {api_key}"},
                    timeout=10.0
                )
                return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> List[str]:
        # OpenRouter has 100+ models. We return a few popular ones for UI defaults.
        # Users can manually type any model ID in the UI if needed.
        return [
            "meta-llama/llama-3.1-70b-instruct",
            "meta-llama/llama-3.1-405b-instruct",
            "anthropic/claude-3.5-sonnet",
            "google/gemini-pro-1.5",
            "deepseek/deepseek-coder",
        ]

    async def chat(self, messages: List[dict], model: str, temperature: float = 0.7) -> str:
        api_key = self._get_api_key()
        if not api_key:
            raise Exception("OpenRouter API key not configured")

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "HTTP-Referer": "http://localhost:3000",
                    "X-Title": "Conclave AI OS",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                },
                timeout=60.0
            )
            resp.raise_for_status()
            data = resp.json()
            return data["choices"][0]["message"]["content"]

    async def chat_stream(self, messages: List[dict], model: str, temperature: float = 0.7) -> AsyncGenerator[str, None]:
        api_key = self._get_api_key()
        if not api_key:
            raise Exception("OpenRouter API key not configured")

        async with httpx.AsyncClient() as client:
            async with client.stream(
                "POST",
                "https://openrouter.ai/api/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "HTTP-Referer": "http://localhost:3000",
                    "X-Title": "Conclave AI OS",
                    "Content-Type": "application/json"
                },
                json={
                    "model": model,
                    "messages": messages,
                    "temperature": temperature,
                    "stream": True,
                },
                timeout=60.0
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:].strip()
                        if data_str == "[DONE]":
                            break
                        try:
                            data = json.loads(data_str)
                            content = data["choices"][0]["delta"].get("content")
                            if content:
                                yield content
                        except Exception:
                            pass
