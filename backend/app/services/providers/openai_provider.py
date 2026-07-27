"""
OpenAI Provider implementation
"""
import json
import logging
from typing import AsyncGenerator, List, Optional
import httpx

from app.core.config import settings
from app.services.providers.base import AIProvider

logger = logging.getLogger(__name__)

class OpenAIProvider(AIProvider):
    @property
    def id(self) -> str:
        return "openai"

    @property
    def name(self) -> str:
        return "OpenAI"
        
    def _get_api_key(self) -> Optional[str]:
        # TODO: read from settings/db properly in the final implementation.
        # For now, it could be loaded from env or we assume settings object holds it if populated
        return getattr(settings, "OPENAI_API_KEY", None)

    def is_configured(self) -> bool:
        return bool(self._get_api_key())

    async def test_connection(self) -> bool:
        api_key = self._get_api_key()
        if not api_key:
            return False
        
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    "https://api.openai.com/v1/models",
                    headers={"Authorization": f"Bearer {api_key}"},
                    timeout=10.0
                )
                return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> List[str]:
        return ["gpt-4o", "gpt-4o-mini", "o1-preview", "o1-mini"]

    async def chat(self, messages: List[dict], model: str, temperature: float = 0.7) -> str:
        api_key = self._get_api_key()
        if not api_key:
            raise Exception("OpenAI API key not configured")

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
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
            raise Exception("OpenAI API key not configured")

        async with httpx.AsyncClient() as client:
            async with client.stream(
                "POST",
                "https://api.openai.com/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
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
