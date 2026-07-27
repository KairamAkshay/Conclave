"""
Conclave — Session & Message ORM Models

A Session represents one conversation with the AI Council.
Messages are the individual turns within a session.
"""

from sqlalchemy import Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel


class Session(BaseModel):
    """
    Represents a single AI Council deliberation session.
    Contains the full conversation history and outcome metadata.
    """

    __tablename__ = "sessions"

    # ── Identity ──────────────────────────────────────────────────────────────
    title: Mapped[str] = mapped_column(
        String(512), nullable=True,
        comment="Auto-generated or user-provided title"
    )
    status: Mapped[str] = mapped_column(
        String(32), default="active", nullable=False,
        comment="active | completed | failed | archived"
    )

    # ── Council Config ────────────────────────────────────────────────────────
    council_config: Mapped[str] = mapped_column(
        Text, nullable=True,
        comment="JSON snapshot of the council configuration used"
    )
    experts_used: Mapped[str] = mapped_column(
        Text, nullable=True,
        comment="Comma-separated list of expert roles activated"
    )

    # ── Outcome Metrics ───────────────────────────────────────────────────────
    message_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_tokens_used: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    total_duration_ms: Mapped[float] = mapped_column(Float, nullable=True)
    final_confidence_score: Mapped[float] = mapped_column(
        Float, nullable=True,
        comment="Final confidence score 0.0-1.0 from the Judge"
    )
    consensus_reached: Mapped[bool] = mapped_column(
        default=False, nullable=False
    )

    # ── Relationships ─────────────────────────────────────────────────────────
    messages: Mapped[list["Message"]] = relationship(
        "Message",
        back_populates="session",
        cascade="all, delete-orphan",
        order_by="Message.created_at",
    )

    def __repr__(self) -> str:
        return (
            f"<Session id={self.id[:8]} "
            f"status={self.status} "
            f"messages={self.message_count}>"
        )


class Message(BaseModel):
    """
    Represents a single turn in a Session.
    Covers user inputs, expert outputs, judge evaluations, and system messages.
    """

    __tablename__ = "messages"

    # ── Foreign Key ───────────────────────────────────────────────────────────
    session_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("sessions.id", ondelete="CASCADE"),
        nullable=False, index=True
    )

    # ── Content ───────────────────────────────────────────────────────────────
    role: Mapped[str] = mapped_column(
        String(64), nullable=False,
        comment="user | planner | expert | judge | critic | devils_advocate | system"
    )
    expert_name: Mapped[str] = mapped_column(
        String(128), nullable=True,
        comment="Specific expert identifier (e.g., coding_expert, security_expert)"
    )
    model_used: Mapped[str] = mapped_column(
        String(256), nullable=True,
        comment="Ollama model tag used for this message"
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)

    # ── Metrics ───────────────────────────────────────────────────────────────
    tokens_used: Mapped[int] = mapped_column(Integer, nullable=True)
    duration_ms: Mapped[float] = mapped_column(Float, nullable=True)
    confidence_score: Mapped[float] = mapped_column(Float, nullable=True)

    # ── Metadata ──────────────────────────────────────────────────────────────
    reasoning_summary: Mapped[str] = mapped_column(
        Text, nullable=True,
        comment="Brief reasoning summary shown in the explainability panel"
    )

    # ── Relationships ─────────────────────────────────────────────────────────
    session: Mapped["Session"] = relationship("Session", back_populates="messages")

    def __repr__(self) -> str:
        preview = self.content[:40] if self.content else ""
        return (
            f"<Message id={self.id[:8]} "
            f"role={self.role} "
            f"expert={self.expert_name} "
            f"'{preview}...'>"
        )
