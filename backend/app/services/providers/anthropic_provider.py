"""
Anthropic Provider implementation
"""
import json
import logging
from typing import AsyncGenerator, List, Optional
import httpx

from app.core.config import settings
from app.services.providers.base import AIProvider

logger = logging.getLogger(__name__)

class AnthropicProvider(AIProvider):
    @property
    def id(self) -> str:
        return "anthropic"

    @property
    def name(self) -> str:
        return "Anthropic"
        
    def _get_api_key(self) -> Optional[str]:
        return getattr(settings, "ANTHROPIC_API_KEY", None)

    def is_configured(self) -> bool:
        return bool(self._get_api_key())

    async def test_connection(self) -> bool:
        api_key = self._get_api_key()
        if not api_key:
            return False
        
        try:
            async with httpx.AsyncClient() as client:
                # Anthropic doesn't have a simple GET /models yet that works well for a test ping.
                # So we just do a simple test completion request with max_tokens=1
                resp = await client.post(
                    "https://api.anthropic.com/v1/messages",
                    headers={
                        "x-api-key": api_key,
                        "anthropic-version": "2023-06-01",
                        "Content-Type": "application/json"
                    },
                    json={
                        "model": "claude-3-haiku-20240307",
                        "max_tokens": 1,
                        "messages": [{"role": "user", "content": "hello"}]
                    },
                    timeout=10.0
                )
                return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> List[str]:
        return ["claude-3-5-sonnet-20240620", "claude-3-opus-20240229", "claude-3-haiku-20240307"]

    async def chat(self, messages: List[dict], model: str, temperature: float = 0.7) -> str:
        api_key = self._get_api_key()
        if not api_key:
            raise Exception("Anthropic API key not configured")
            
        # Convert messages format if needed (Anthropic prefers alternating roles starting with user)
        # Note: In a real robust implementation, we would collapse adjacent same-roles, etc.
        anthropic_messages = []
        system_prompt = None
        
        for msg in messages:
            if msg["role"] == "system":
                system_prompt = msg["content"]
            else:
                anthropic_messages.append(msg)

        payload = {
            "model": model,
            "messages": anthropic_messages,
            "max_tokens": 4096,
            "temperature": temperature,
        }
        if system_prompt:
            payload["system"] = system_prompt

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json"
                },
                json=payload,
                timeout=60.0
            )
            resp.raise_for_status()
            data = resp.json()
            return data["content"][0]["text"]

    async def chat_stream(self, messages: List[dict], model: str, temperature: float = 0.7) -> AsyncGenerator[str, None]:
        api_key = self._get_api_key()
        if not api_key:
            raise Exception("Anthropic API key not configured")

        anthropic_messages = []
        system_prompt = None
        
        for msg in messages:
            if msg["role"] == "system":
                system_prompt = msg["content"]
            else:
                anthropic_messages.append(msg)

        payload = {
            "model": model,
            "messages": anthropic_messages,
            "max_tokens": 4096,
            "temperature": temperature,
            "stream": True
        }
        if system_prompt:
            payload["system"] = system_prompt

        async with httpx.AsyncClient() as client:
            async with client.stream(
                "POST",
                "https://api.anthropic.com/v1/messages",
                headers={
                    "x-api-key": api_key,
                    "anthropic-version": "2023-06-01",
                    "Content-Type": "application/json"
                },
                json=payload,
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
                            if data.get("type") == "content_block_delta" and "delta" in data:
                                yield data["delta"].get("text", "")
                        except Exception:
                            pass
