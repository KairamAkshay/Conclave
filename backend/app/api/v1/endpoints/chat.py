"""
Conclave — Chat Streaming API Endpoint

Wraps the Council Deliberation Engine in a Server-Sent Events (SSE) stream.
The frontend receives real-time progress events as the council works through
its pipeline: init → planning → experts → devil's advocate → judge → done.
"""

import json
import logging
import time
import uuid
from typing import AsyncGenerator

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from app.services.council.engine import CouncilEngine
from app.services.council.experts import ExpertRegistry, PREFERRED_MODELS
from app.services.council.constitution import get_expert_display_name
from app.services.council.models import DeliberationState
from app.services.ollama_client import ollama_client

logger = logging.getLogger(__name__)
router = APIRouter()


class ChatRequest(BaseModel):
    message: str
    preferred_model: str | None = None
    conversation_id: str | None = None


def _sse_event(event: str, data: dict) -> str:
    """Format a Server-Sent Event string."""
    return f"event: {event}\ndata: {json.dumps(data)}\n\n"


@router.post(
    "/stream",
    summary="Stream a chat response via SSE",
    description=(
        "Sends the user's message through the Council Deliberation Engine "
        "and streams real-time progress events back via Server-Sent Events."
    ),
)
async def chat_stream(request: ChatRequest) -> StreamingResponse:
    """
    SSE endpoint that wraps the full council deliberation.
    
    Events emitted:
      - status:   { stage, message }           — Progress updates
      - answer:   { content, session_id, ... }  — Final synthesized answer
      - error:    { message }                   — Fatal error
      - done:     {}                            — Stream complete
    """

    async def event_generator() -> AsyncGenerator[str, None]:
        from app.services.router.smart_router import SmartRouter
        from app.api.v1.endpoints.settings import _IN_MEMORY_PREF
        
        engine = CouncilEngine(client=SmartRouter())
        start = time.perf_counter()
        session_id = str(uuid.uuid4())

        # ── 1. Environment Check ──────────────────────────────────────────
        yield _sse_event("status", {
            "stage": "init",
            "message": "Connecting to AI runtime..."
        })

        if _IN_MEMORY_PREF == "cloud":
            model = "auto-cloud"
        else:
            status = await ollama_client.get_status()
            if not status.available and _IN_MEMORY_PREF == "local":
                yield _sse_event("error", {
                    "message": "Ollama is not running. Please start the Ollama service."
                })
                yield _sse_event("done", {})
                return

            prefs = [request.preferred_model] if request.preferred_model else PREFERRED_MODELS
            model = await ollama_client.get_best_available_model(prefs)
            
            if not model and _IN_MEMORY_PREF == "local":
                yield _sse_event("error", {
                    "message": "No AI models installed. Go to the Model Library to install one."
                })
                yield _sse_event("done", {})
                return
                
            if not model:
                model = "auto-cloud"

        yield _sse_event("status", {
            "stage": "init",
            "message": f"Using model: {model}"
        })

        # ── 2. Planning ───────────────────────────────────────────────────
        yield _sse_event("status", {
            "stage": "planning",
            "message": "Planner is analyzing the task..."
        })

        try:
            plan = await engine.planner.plan(request.message, model)
            experts_selected = plan.selected_experts
            yield _sse_event("status", {
                "stage": "planning",
                "message": f"Plan ready — activating {', '.join(experts_selected)}"
            })
        except Exception as e:
            logger.exception("Planner failed")
            yield _sse_event("error", {"message": f"Planning failed: {e}"})
            yield _sse_event("done", {})
            return

        # ── 3. Expert Execution ───────────────────────────────────────────
        expert_turns = []
        for i, role_name in enumerate(experts_selected):
            role = ExpertRegistry.resolve(role_name)
            if not role:
                continue

            yield _sse_event("status", {
                "stage": "experts",
                "message": f"{get_expert_display_name(role)} is working... ({i+1}/{len(experts_selected)})"
            })

            turn = await engine.expert_runner.run(
                role=role,
                query=request.message,
                model=model,
            )
            expert_turns.append(turn)

        if not any(not t.error and t.content for t in expert_turns):
            yield _sse_event("error", {"message": "All experts failed."})
            yield _sse_event("done", {})
            return

        # ── 4. Devil's Advocate ───────────────────────────────────────────
        yield _sse_event("status", {
            "stage": "critique",
            "message": "Devil's Advocate is challenging the responses..."
        })

        da_turn = await engine.da_runner.run(
            original_query=request.message,
            expert_turns=expert_turns,
            model=model,
        )

        yield _sse_event("status", {
            "stage": "critique",
            "message": f"Critique complete — verdict: {da_turn.verdict}"
        })

        # ── 5. Judge Synthesis ────────────────────────────────────────────
        yield _sse_event("status", {
            "stage": "judging",
            "message": "Judge is synthesizing the final answer..."
        })

        judge_turn = await engine.judge_runner.run(
            original_query=request.message,
            expert_turns=expert_turns,
            da_critique=da_turn.content if not da_turn.error else "No critique available.",
            model=model,
        )

        # ── 6. Final Answer ──────────────────────────────────────────────
        duration_ms = (time.perf_counter() - start) * 1000

        final_content = judge_turn.synthesis if not judge_turn.error else ""
        if not final_content:
            # Fallback: use the best expert response
            for t in expert_turns:
                if t.content and not t.error:
                    final_content = t.content
                    break

        yield _sse_event("answer", {
            "content": final_content,
            "session_id": session_id,
            "model_used": model,
            "confidence": judge_turn.confidence if not judge_turn.error else 0.0,
            "experts_used": [t.display_name for t in expert_turns if not t.error],
            "duration_ms": round(duration_ms, 1),
        })

        yield _sse_event("done", {})

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )
