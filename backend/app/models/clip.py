"""
Clip and ClipAnalysis models — video uploads and their AI-generated analysis.
"""

import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..core.database import Base


class Clip(Base):
    __tablename__ = "clips"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    user_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("users.id"), nullable=False, index=True
    )
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, default="")
    game: Mapped[str] = mapped_column(String(50), nullable=False, default="valorant")
    file_path: Mapped[str] = mapped_column(String(500), nullable=False)
    file_size_mb: Mapped[float] = mapped_column(Float, default=0.0)
    duration_seconds: Mapped[int] = mapped_column(Integer, default=0)
    status: Mapped[str] = mapped_column(
        String(20), default="uploaded"
    )  # uploaded, processing, analyzed, failed
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    user = relationship("User", back_populates="clips")
    analysis = relationship("ClipAnalysis", back_populates="clip", uselist=False, cascade="all, delete-orphan")


class ClipAnalysis(Base):
    __tablename__ = "clip_analyses"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=lambda: str(uuid.uuid4())
    )
    clip_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("clips.id"), nullable=False, unique=True
    )

    # Overall scores (0-100)
    overall_score: Mapped[int] = mapped_column(Integer, default=0)
    aim_score: Mapped[int] = mapped_column(Integer, default=0)
    positioning_score: Mapped[int] = mapped_column(Integer, default=0)
    utility_score: Mapped[int] = mapped_column(Integer, default=0)
    game_sense_score: Mapped[int] = mapped_column(Integer, default=0)
    crosshair_placement_score: Mapped[int] = mapped_column(Integer, default=0)

    # AI-generated text feedback
    summary: Mapped[str] = mapped_column(Text, default="")
    mistakes: Mapped[str] = mapped_column(Text, default="")  # JSON array of mistakes
    improvements: Mapped[str] = mapped_column(Text, default="")  # JSON array of tips
    pro_comparison: Mapped[str] = mapped_column(Text, default="")  # How a pro would play differently

    # Timestamps of key moments (JSON: [{"time": 12.5, "event": "missed spray transfer"}])
    key_moments: Mapped[str] = mapped_column(Text, default="[]")

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    clip = relationship("Clip", back_populates="analysis")
