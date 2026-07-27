"""
Conclave — Council API Endpoints

POST /api/v1/council/deliberate   → Run a full council deliberation session
"""

import logging

from fastapi import APIRouter

from app.schemas.common import SuccessResponse
from app.schemas.council import DeliberationRequest, DeliberationResponse
from app.services.council.engine import CouncilEngine

logger = logging.getLogger(__name__)
router = APIRouter()


@router.post(
    "/deliberate",
    response_model=SuccessResponse[DeliberationResponse],
    summary="Run AI Council Deliberation",
    description=(
        "Submits a query to the AI Council. The engine automatically decomposes "
        "the task via the Planner, routes it to the selected Experts, critiques it "
        "with the Devil's Advocate, and produces a final synthesized answer via the Judge."
    ),
)
async def run_deliberation(
    request: DeliberationRequest,
) -> SuccessResponse[DeliberationResponse]:
    engine = CouncilEngine()
    
    # Run the full pipeline (this will block until complete for now, 
    # future iterations can stream this via WebSockets or SSE)
    state = await engine.run_deliberation(
        query=request.query,
        preferred_model=request.preferred_model,
    )

    # Ensure response field is explicitly set
    state.response = state.final_response
    
    # Dump state to dict for validation
    dumped_state = state.model_dump()

    # Step 2 & Step 4 Debug Logging
    print("==================================================")
    print("Incoming Prompt:", request.query)
    print("Selected Pipeline:", state.pipeline_mode)
    print("Selected Models:", state.model_selected)
    print("Raw Ollama Response:", getattr(state, "raw_ollama_response", state.final_response))
    print("Expert Outputs:", [t.content for t in state.expert_turns])
    print("Judge Output:", state.judge.synthesis if state.judge else None)
    print("Guardian Output:", state.guardian if state.guardian else None)
    print("Architect Output:", state.architect if state.architect else None)
    print("Final Response:", state.final_response)
    print("Returned JSON:", dumped_state)
    print("==================================================")

    # Step 4 verification print
    print(state.final_response)

    response_data = DeliberationResponse.model_validate(dumped_state)
    
    return SuccessResponse(
        data=response_data,
        message="Deliberation completed successfully",
    )
