"""
Expert Analytics Service
"""
from sqlalchemy import select, func
from app.core.database import AsyncSessionLocal
from app.models.intelligence import ExpertMetric, TaskOutcome

class ExpertAnalyticsService:
    """
    Aggregates metrics for experts and tasks.
    """
    
    @staticmethod
    async def get_expert_rankings():
        """Returns analytics for all experts."""
        async with AsyncSessionLocal() as session:
            # Group by role
            stmt = select(
                ExpertMetric.role,
                func.count(ExpertMetric.id).label("total_runs"),
                func.sum(func.cast(ExpertMetric.success, func.Integer())).label("successful_runs"),
                func.avg(ExpertMetric.duration_ms).label("avg_latency_ms"),
                func.avg(ExpertMetric.tokens_generated).label("avg_tokens"),
            ).group_by(ExpertMetric.role)
            
            result = await session.execute(stmt)
            
            rankings = []
            for row in result:
                total = row.total_runs
                success = row.successful_runs
                success_rate = (success / total) * 100 if total > 0 else 0
                
                rankings.append({
                    "role": row.role,
                    "total_runs": total,
                    "success_rate": round(success_rate, 2),
                    "avg_latency_ms": round(row.avg_latency_ms or 0, 1),
                    "avg_tokens": round(row.avg_tokens or 0, 1),
                })
                
            # Sort by success rate then latency
            rankings.sort(key=lambda x: (-x["success_rate"], x["avg_latency_ms"]))
            return rankings

    @staticmethod
    async def get_recent_tasks(limit: int = 50):
        """Returns recent task outcomes."""
        async with AsyncSessionLocal() as session:
            stmt = select(TaskOutcome).order_by(TaskOutcome.created_at.desc()).limit(limit)
            result = await session.execute(stmt)
            
            tasks = []
            for row in result.scalars():
                tasks.append({
                    "id": row.id,
                    "session_id": row.session_id,
                    "created_at": row.created_at.isoformat(),
                    "task_type": row.task_type,
                    "complexity": row.complexity,
                    "models_used": row.models_used.split(",") if row.models_used else [],
                    "experts_used": row.experts_used.split(",") if row.experts_used else [],
                    "total_duration_ms": row.total_duration_ms,
                    "success": row.success,
                    "confidence": row.confidence,
                })
            return tasks
