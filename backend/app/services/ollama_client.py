"""
Conclave — Ollama Async Client

Thin, typed async wrapper around the Ollama HTTP API.
Handles model listing, chat completions, and streaming.
All methods are fault-tolerant and return typed results.
"""

import logging
import time
from typing import AsyncIterator, Optional

import httpx
from pydantic import BaseModel

from app.core.config import settings

logger = logging.getLogger(__name__)


# ── Response Models ───────────────────────────────────────────────────────────

class OllamaModel(BaseModel):
    name: str
    size: int = 0
    digest: Optional[str] = None
    modified_at: Optional[str] = None


class ChatMessage(BaseModel):
    role: str  # system | user | assistant
    content: str


class ChatResponse(BaseModel):
    model: str
    message: ChatMessage
    done: bool = True
    total_duration: Optional[int] = None   # nanoseconds
    eval_count: Optional[int] = None        # tokens generated
    prompt_eval_count: Optional[int] = None


class OllamaStatus(BaseModel):
    available: bool
    base_url: str
    models: list[OllamaModel] = []
    error: Optional[str] = None


# ── Client ────────────────────────────────────────────────────────────────────

class OllamaClient:
    """
    Async client for the Ollama local inference server.
    Instantiate once and reuse across requests.
    """

    def __init__(self, base_url: Optional[str] = None, timeout: int = 120) -> None:
        self.base_url = (base_url or settings.OLLAMA_BASE_URL).rstrip("/")
        self.timeout = timeout

    # ── Status & Discovery ────────────────────────────────────────────────────

    async def get_status(self) -> OllamaStatus:
        """Check Ollama availability and return all available models."""
        try:
            async with httpx.AsyncClient(timeout=5.0) as client:
                resp = await client.get(f"{self.base_url}/api/tags")
                if resp.status_code != 200:
                    return OllamaStatus(
                        available=False,
                        base_url=self.base_url,
                        error=f"HTTP {resp.status_code}",
                    )
                data = resp.json()
                models = [
                    OllamaModel(
                        name=m.get("name", ""),
                        size=m.get("size", 0),
                        digest=m.get("digest"),
                        modified_at=m.get("modified_at"),
                    )
                    for m in data.get("models", [])
                ]
                return OllamaStatus(
                    available=True,
                    base_url=self.base_url,
                    models=models,
                )
        except Exception as e:
            return OllamaStatus(
                available=False,
                base_url=self.base_url,
                error=str(e),
            )

    async def list_models(self) -> list[OllamaModel]:
        """Return all installed models. Returns empty list if Ollama is unavailable."""
        status = await self.get_status()
        return status.models

    async def is_model_available(self, model_name: str) -> bool:
        """Check if a specific model is installed."""
        models = await self.list_models()
        model_names = {m.name for m in models}
        # Also check without tag suffix
        base_names = {m.name.split(":")[0] for m in models}
        return model_name in model_names or model_name.split(":")[0] in base_names

    async def get_best_available_model(
        self, preferred: list[str]
    ) -> Optional[str]:
        """
        Return the first model from the preferred list that is installed.
        Falls back to any available model if none of the preferred are found.
        """
        models = await self.list_models()
        if not models:
            return None

        installed_names = {m.name for m in models}
        installed_bases = {m.name.split(":")[0]: m.name for m in models}

        for pref in preferred:
            if pref in installed_names:
                return pref
            base = pref.split(":")[0]
            if base in installed_bases:
                return installed_bases[base]

        # Fall back to first available
        return models[0].name

    # ── Model Management ──────────────────────────────────────────────────────

    async def pull_model_stream(self, model: str) -> AsyncIterator[dict]:
        """
        Stream the download progress of a model.
        Yields dicts like {"status": "downloading digestname", "digest": "...", "total": 123, "completed": 12}
        """
        import json
        payload = {"name": model, "stream": True}
        
        try:
            # High timeout for downloading large models
            async with httpx.AsyncClient(timeout=3600.0) as client:
                async with client.stream(
                    "POST", f"{self.base_url}/api/pull", json=payload
                ) as resp:
                    resp.raise_for_status()
                    async for line in resp.aiter_lines():
                        if not line:
                            continue
                        try:
                            yield json.loads(line)
                        except json.JSONDecodeError:
                            continue
        except Exception as e:
            logger.error(f"Failed to pull model {model}: {e}")
            yield {"status": "error", "error": str(e)}

    async def delete_model(self, model: str) -> bool:
        """Delete a model from the local Ollama registry."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.request(
                    "DELETE",
                    f"{self.base_url}/api/delete",
                    json={"name": model},
                )
                if resp.status_code == 200:
                    return True
                if resp.status_code == 404:
                    return True # Already deleted/doesn't exist
                logger.error(f"Ollama delete returned {resp.status_code}: {resp.text}")
                return False
        except Exception as e:
            logger.error(f"Failed to delete model {model}: {e}")
            return False

    # ── Chat Completion ───────────────────────────────────────────────────────

    async def chat(
        self,
        model: str,
        messages: list[ChatMessage],
        temperature: float = 0.7,
        max_tokens: Optional[int] = None,
    ) -> ChatResponse:
        """
        Send a chat completion request to Ollama.
        Returns the full response after generation completes.
        """
        start = time.perf_counter()

        payload: dict = {
            "model": model,
            "messages": [m.model_dump() for m in messages],
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens or -1,
            },
        }

        logger.info("[OLLAMA VERIFICATION] Selected Model: %s", model)
        logger.info("[OLLAMA VERIFICATION] Prompt Sent: %s", messages[-1].content if messages else "")

        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                resp = await client.post(
                    f"{self.base_url}/api/chat",
                    json=payload,
                )
                duration_ms = (time.perf_counter() - start) * 1000
                logger.info("[OLLAMA VERIFICATION] HTTP Status: %d | Response Time: %.1fms", resp.status_code, duration_ms)
                resp.raise_for_status()
                data = resp.json()

                raw_content = data.get("message", {}).get("content", "")
                logger.info("[OLLAMA VERIFICATION] Raw Response: %s", raw_content[:200] if raw_content else "<EMPTY>")

                return ChatResponse(
                    model=data.get("model", model),
                    message=ChatMessage(
                        role=data.get("message", {}).get("role", "assistant"),
                        content=raw_content,
                    ),
                    done=data.get("done", True),
                    total_duration=data.get("total_duration"),
                    eval_count=data.get("eval_count"),
                    prompt_eval_count=data.get("prompt_eval_count"),
                )

        except httpx.TimeoutException:
            raise RuntimeError(
                f"Ollama request timed out after {self.timeout}s for model '{model}'"
            )
        except httpx.HTTPStatusError as e:
            raise RuntimeError(
                f"Ollama returned HTTP {e.response.status_code}: {e.response.text[:200]}"
            )
        except Exception as e:
            raise RuntimeError(f"Ollama chat failed: {e}")

    async def chat_stream(
        self,
        model: str,
        messages: list[ChatMessage],
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        """
        Stream chat completions token by token.
        Yields string chunks as they arrive from Ollama.
        """
        import json

        payload = {
            "model": model,
            "messages": [m.model_dump() for m in messages],
            "stream": True,
            "options": {"temperature": temperature},
        }

        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST", f"{self.base_url}/api/chat", json=payload
            ) as resp:
                resp.raise_for_status()
                async for line in resp.aiter_lines():
                    if not line:
                        continue
                    try:
                        chunk = json.loads(line)
                        token = chunk.get("message", {}).get("content", "")
                        if token:
                            yield token
                        if chunk.get("done"):
                            break
                    except json.JSONDecodeError:
                        continue

    # ── Simple Generate ───────────────────────────────────────────────────────

    async def generate_stream(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
    ) -> AsyncIterator[str]:
        """
        Stream a simple generate request token by token.
        Wraps the chat_stream endpoint with a system+user message pair.
        """
        messages: list[ChatMessage] = []
        if system:
            messages.append(ChatMessage(role="system", content=system))
        messages.append(ChatMessage(role="user", content=prompt))

        async for token in self.chat_stream(model=model, messages=messages, temperature=temperature):
            yield token

    async def generate(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
    ) -> str:
        """
        Convenience method: send a single prompt and return the response text.
        Uses the chat endpoint internally for consistent behavior.
        """
        messages: list[ChatMessage] = []
        if system:
            messages.append(ChatMessage(role="system", content=system))
        messages.append(ChatMessage(role="user", content=prompt))

        response = await self.chat(model=model, messages=messages, temperature=temperature)
        return response.message.content


# ── Singleton ─────────────────────────────────────────────────────────────────
ollama_client = OllamaClient()
