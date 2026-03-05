"""
Clip and analysis request/response schemas.
"""

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ClipUpload(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    game: str = "valorant"


class ClipResponse(BaseModel):
    id: str
    user_id: str
    title: str
    description: str
    game: str
    file_size_mb: float
    duration_seconds: int
    status: str
    created_at: datetime
    analysis: Optional["AnalysisResponse"] = None

    model_config = {"from_attributes": True}


class AnalysisResponse(BaseModel):
    id: str
    clip_id: str
    overall_score: int
    aim_score: int
    positioning_score: int
    utility_score: int
    game_sense_score: int
    crosshair_placement_score: int
    summary: str
    mistakes: str
    improvements: str
    pro_comparison: str
    key_moments: str
    created_at: datetime

    model_config = {"from_attributes": True}


class AnalysisSummary(BaseModel):
    total_clips: int
    average_score: float
    best_category: str
    worst_category: str
    recent_trend: str  # "improving", "declining", "stable"
