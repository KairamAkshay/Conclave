"""
SQLAlchemy ORM models for the Intelligence Layer
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Float, Boolean, DateTime
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class TaskOutcome(Base):
    """
    Stores metadata about completed deliberation tasks.
    We NEVER store chain-of-thought, only routing metadata.
    """
    __tablename__ = "task_outcomes"
    
    id = Column(Integer, primary_key=True, index=True)
    session_id = Column(String, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    task_type = Column(String, index=True)
    complexity = Column(String)
    
    # Comma separated lists
    models_used = Column(String)
    experts_used = Column(String)
    
    total_duration_ms = Column(Integer)
    success = Column(Boolean)
    confidence = Column(Float)
    
    # Store stringified JSON of the error if failed
    error_summary = Column(String, nullable=True)


class ExpertMetric(Base):
    """
    Tracks analytical performance of individual expert roles over time.
    """
    __tablename__ = "expert_metrics"
    
    id = Column(Integer, primary_key=True, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    session_id = Column(String, index=True)
    
    role = Column(String, index=True) # e.g., 'researcher', 'judge'
    model_used = Column(String, index=True)
    
    duration_ms = Column(Integer)
    tokens_generated = Column(Integer)
    tokens_input = Column(Integer)
    
    success = Column(Boolean)
    error_message = Column(String, nullable=True)
