"""
Conclave Inference Client Interface
"""
from abc import ABC, abstractmethod
from typing import AsyncGenerator, List, Optional
from pydantic import BaseModel

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatResponse(BaseModel):
    model: str
    message: ChatMessage
    done: bool = True
    total_duration: Optional[int] = None   # nanoseconds
    eval_count: Optional[int] = None        # tokens generated
    prompt_eval_count: Optional[int] = None

class InferenceClient(ABC):
    """
    Abstract interface for communicating with AI models.
    Implemented by both direct provider wrappers (like OllamaClient)
    and smart routing layers (like SmartRouter).
    """
    
    @abstractmethod
    async def chat(
        self,
        model: str,
        messages: List[ChatMessage],
        temperature: float = 0.7,
        **kwargs
    ) -> ChatResponse:
        pass

    @abstractmethod
    async def generate(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ) -> str:
        pass

    @abstractmethod
    async def generate_stream(
        self,
        model: str,
        prompt: str,
        system: Optional[str] = None,
        temperature: float = 0.7,
        **kwargs
    ) -> AsyncGenerator[str, None]:
        pass
