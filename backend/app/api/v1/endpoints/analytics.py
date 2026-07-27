"""
Analytics and Intelligence APIs
"""
from fastapi import APIRouter
from app.schemas.common import SuccessResponse
from app.services.intelligence.analytics import ExpertAnalyticsService

router = APIRouter()

@router.get("/experts", response_model=SuccessResponse)
async def get_expert_analytics():
    """Returns aggregated performance metrics for all experts."""
    rankings = await ExpertAnalyticsService.get_expert_rankings()
    return SuccessResponse(
        data=rankings,
        message="Expert analytics retrieved"
    )

@router.get("/tasks", response_model=SuccessResponse)
async def get_task_history():
    """Returns a history of completed tasks and their outcomes."""
    tasks = await ExpertAnalyticsService.get_recent_tasks()
    return SuccessResponse(
        data=tasks,
        message="Task history retrieved"
    )
