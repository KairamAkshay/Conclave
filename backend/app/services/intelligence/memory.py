"""
Reasoning Memory Service
"""
import logging
from app.core.database import AsyncSessionLocal
from app.models.intelligence import TaskOutcome, ExpertMetric
from app.services.council.models import DeliberationState

logger = logging.getLogger(__name__)

class ReasoningMemoryService:
    """
    Saves metadata about a completed task to the database.
    Ensures that no CoT (chain-of-thought) is ever saved.
    """
    
    @staticmethod
    async def save_deliberation_outcome(state: DeliberationState):
        if not state.session_id:
            return
            
        try:
            async with AsyncSessionLocal() as session:
                # 1. Save Task Outcome
                success = False
                confidence = 0.0
                if state.judge and not state.judge.error:
                    success = state.judge.consensus
                    confidence = state.judge.confidence
                
                models_used = set()
                experts_used = set()
                
                if state.plan:
                    models_used.add(state.plan.model_used)
                
                for t in state.expert_turns:
                    if t.model_used:
                        models_used.add(t.model_used)
                    experts_used.add(t.role.value)
                    
                if state.devils_advocate and state.devils_advocate.model_used:
                    models_used.add(state.devils_advocate.model_used)
                if state.judge and state.judge.model_used:
                    models_used.add(state.judge.model_used)
                
                outcome = TaskOutcome(
                    session_id=state.session_id,
                    task_type=state.plan.task_type if state.plan else "unknown",
                    complexity=state.plan.complexity if state.plan else "unknown",
                    models_used=",".join(filter(None, models_used)),
                    experts_used=",".join(experts_used),
                    total_duration_ms=state.total_duration_ms,
                    success=success,
                    confidence=confidence,
                    error_summary=";".join(state.stage_errors) if state.stage_errors else None
                )
                session.add(outcome)
                
                # 2. Save Expert Metrics
                for t in state.expert_turns:
                    metric = ExpertMetric(
                        session_id=state.session_id,
                        role=t.role.value,
                        model_used=t.model_used or "unknown",
                        duration_ms=t.duration_ms,
                        tokens_generated=t.tokens_generated,
                        tokens_input=t.tokens_input,
                        success=not bool(t.error),
                        error_message=t.error
                    )
                    session.add(metric)
                    
                if state.devils_advocate:
                    session.add(ExpertMetric(
                        session_id=state.session_id,
                        role="devils_advocate",
                        model_used=state.devils_advocate.model_used or "unknown",
                        duration_ms=state.devils_advocate.duration_ms,
                        success=not bool(state.devils_advocate.error),
                        error_message=state.devils_advocate.error
                    ))
                    
                if state.judge:
                    session.add(ExpertMetric(
                        session_id=state.session_id,
                        role="judge",
                        model_used=state.judge.model_used or "unknown",
                        duration_ms=state.judge.duration_ms,
                        success=not bool(state.judge.error),
                        error_message=state.judge.error
                    ))
                    
                await session.commit()
                logger.info("Saved reasoning memory for session %s", state.session_id)
                
        except Exception as e:
            logger.error("Failed to save reasoning memory: %s", e)
