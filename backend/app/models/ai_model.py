"""
Conclave — AI Model Registry ORM Model

Tracks every AI model known to Conclave — whether installed or in the catalog.
This is the source of truth for the Model Library feature.
"""

from sqlalchemy import Boolean, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseModel


class AIModel(BaseModel):
    """
    Represents a single AI model entry in the Conclave model registry.
    Covers both Ollama-managed models and future cloud model integrations.
    """

    __tablename__ = "ai_models"

    # ── Identity ──────────────────────────────────────────────────────────────
    name: Mapped[str] = mapped_column(
        String(256), nullable=False, unique=True, index=True
    )
    display_name: Mapped[str] = mapped_column(String(256), nullable=True)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    family: Mapped[str] = mapped_column(
        String(128), nullable=True, comment="llama | mistral | phi | qwen | gemma | ..."
    )
    version: Mapped[str] = mapped_column(String(64), nullable=True)
    license: Mapped[str] = mapped_column(String(128), nullable=True)

    # ── Source ────────────────────────────────────────────────────────────────
    source: Mapped[str] = mapped_column(
        String(64), default="ollama", nullable=False,
        comment="ollama | huggingface | local | cloud"
    )
    ollama_tag: Mapped[str] = mapped_column(String(256), nullable=True)
    pull_url: Mapped[str] = mapped_column(String(512), nullable=True)

    # ── Capabilities ──────────────────────────────────────────────────────────
    supports_vision: Mapped[bool] = mapped_column(Boolean, default=False)
    supports_function_calling: Mapped[bool] = mapped_column(Boolean, default=False)
    supports_reasoning: Mapped[bool] = mapped_column(Boolean, default=False)
    supports_coding: Mapped[bool] = mapped_column(Boolean, default=False)
    supports_embeddings: Mapped[bool] = mapped_column(Boolean, default=False)

    # ── Performance Specs ─────────────────────────────────────────────────────
    context_length: Mapped[int] = mapped_column(
        Integer, default=4096, nullable=False
    )
    parameter_count_b: Mapped[float] = mapped_column(
        Float, nullable=True, comment="Parameter count in billions (e.g., 7.0 for 7B)"
    )
    quantization: Mapped[str] = mapped_column(
        String(32), nullable=True,
        comment="q4_0 | q4_K_M | q8_0 | f16 | ..."
    )
    size_gb: Mapped[float] = mapped_column(Float, nullable=True)
    min_vram_gb: Mapped[float] = mapped_column(Float, nullable=True)
    min_ram_gb: Mapped[float] = mapped_column(Float, nullable=True)
    recommended_vram_gb: Mapped[float] = mapped_column(Float, nullable=True)

    # ── Installation State ────────────────────────────────────────────────────
    is_installed: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    is_recommended: Mapped[bool] = mapped_column(Boolean, default=False)
    install_path: Mapped[str] = mapped_column(String(512), nullable=True)

    # ── Benchmark Results (latest) ────────────────────────────────────────────
    benchmark_tokens_per_second: Mapped[float] = mapped_column(Float, nullable=True)
    benchmark_latency_ms: Mapped[float] = mapped_column(Float, nullable=True)
    benchmark_memory_mb: Mapped[float] = mapped_column(Float, nullable=True)
    benchmark_vram_mb: Mapped[float] = mapped_column(Float, nullable=True)

    # ── Tags ──────────────────────────────────────────────────────────────────
    tags: Mapped[str] = mapped_column(
        Text, nullable=True,
        comment="Comma-separated tags: general,coding,vision,reasoning"
    )

    def __repr__(self) -> str:
        return (
            f"<AIModel name={self.name} "
            f"installed={self.is_installed} "
            f"params={self.parameter_count_b}B>"
        )
