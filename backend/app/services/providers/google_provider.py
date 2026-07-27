"""
Google Provider implementation (Gemini API)
"""
import json
import logging
from typing import AsyncGenerator, List, Optional
import httpx

from app.core.config import settings
from app.services.providers.base import AIProvider

logger = logging.getLogger(__name__)

class GoogleProvider(AIProvider):
    @property
    def id(self) -> str:
        return "google"

    @property
    def name(self) -> str:
        return "Google"
        
    def _get_api_key(self) -> Optional[str]:
        return getattr(settings, "GOOGLE_API_KEY", None)

    def is_configured(self) -> bool:
        return bool(self._get_api_key())

    async def test_connection(self) -> bool:
        api_key = self._get_api_key()
        if not api_key:
            return False
        
        try:
            async with httpx.AsyncClient() as client:
                resp = await client.get(
                    f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}",
                    timeout=10.0
                )
                return resp.status_code == 200
        except Exception:
            return False

    async def list_models(self) -> List[str]:
        return ["gemini-1.5-pro", "gemini-1.5-flash", "gemini-2.0-flash-exp"]

    def _convert_messages(self, messages: List[dict]) -> dict:
        """Convert OpenAI style messages to Gemini style"""
        contents = []
        system_instruction = None
        
        for msg in messages:
            role = msg["role"]
            if role == "system":
                system_instruction = {"parts": [{"text": msg["content"]}]}
            elif role == "user":
                contents.append({"role": "user", "parts": [{"text": msg["content"]}]})
            elif role == "assistant":
                contents.append({"role": "model", "parts": [{"text": msg["content"]}]})
                
        payload = {"contents": contents}
        if system_instruction:
            payload["systemInstruction"] = system_instruction
            
        return payload

    async def chat(self, messages: List[dict], model: str, temperature: float = 0.7) -> str:
        api_key = self._get_api_key()
        if not api_key:
            raise Exception("Google API key not configured")

        payload = self._convert_messages(messages)
        payload["generationConfig"] = {"temperature": temperature}

        async with httpx.AsyncClient() as client:
            resp = await client.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key}",
                headers={"Content-Type": "application/json"},
                json=payload,
                timeout=60.0
            )
            resp.raise_for_status()
            data = resp.json()
            try:
                return data["candidates"][0]["content"]["parts"][0]["text"]
            except (KeyError, IndexError):
                logger.error(f"Unexpected Google API response: {data}")
                return ""

    async def chat_stream(self, messages: List[dict], model: str, temperature: float = 0.7) -> AsyncGenerator[str, None]:
        api_key = self._get_api_key()
        if not api_key:
            raise Exception("Google API key not configured")

        payload = self._convert_messages(messages)
        payload["generationConfig"] = {"temperature": temperature}

        async with httpx.AsyncClient() as client:
            async with client.stream(
                "POST",
                f"https://generativelanguage.googleapis.com/v1beta/models/{model}:streamGenerateContent?alt=sse&key={api_key}",
                headers={"Content-Type": "application/json"},
                json=payload,
                timeout=60.0
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if line.startswith("data: "):
                        data_str = line[6:].strip()
                        if not data_str or data_str == "[DONE]":
                            continue
                        try:
                            data = json.loads(data_str)
                            content = data["candidates"][0]["content"]["parts"][0].get("text")
                            if content:
                                yield content
                        except Exception:
                            pass
