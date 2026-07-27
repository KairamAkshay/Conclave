import asyncio
import logging
from sqlalchemy import select
from app.db.session import async_session_maker
from app.models.intelligence import TaskOutcome, ExpertMetric

logger = logging.getLogger(__name__)

async def seed_demo_data():
    """Seeds the database with interactive demo data if it's empty."""
    async with async_session_maker() as session:
        # Check if DB is already seeded
        result = await session.execute(select(TaskOutcome).limit(1))
        if result.scalar_one_or_none() is not None:
            logger.info("Database already contains tasks. Skipping Demo Seed.")
            return

        logger.info("Initializing Demo Mode. Injecting sample data...")
        
        import uuid
        demo_session_id = str(uuid.uuid4())
        
        # 1. Create a sample Demo Task Outcome
        demo_task = TaskOutcome(
            session_id=demo_session_id,
            task_type="creative_writing",
            complexity="high",
            experts_used="fact_checker,devils_advocate,synthesizer",
            models_used="ollama/llama3,anthropic/claude-3-haiku",
            confidence=0.95,
            total_duration_ms=4500,
            success=True
        )
        
        session.add(demo_task)
        await session.flush()  # To get the ID
        
        # 2. Add some expert metrics for the demo task
        metrics = [
            ExpertMetric(
                session_id=demo_session_id,
                role="fact_checker",
                model_used="ollama/llama3",
                duration_ms=1200,
                tokens_generated=450,
                tokens_input=120,
                success=True
            ),
            ExpertMetric(
                session_id=demo_session_id,
                role="devils_advocate",
                model_used="ollama/llama3",
                duration_ms=1400,
                tokens_generated=510,
                tokens_input=130,
                success=True
            ),
            ExpertMetric(
                session_id=demo_session_id,
                role="synthesizer",
                model_used="anthropic/claude-3-haiku",
                duration_ms=800,
                tokens_generated=220,
                tokens_input=500,
                success=True
            )
        ]
        
        session.add_all(metrics)
        await session.commit()
        logger.info("Demo Mode successfully seeded!")

if __name__ == "__main__":
    asyncio.run(seed_demo_data())
