"""
Clip analysis service — orchestrates video processing and AI feedback generation.
"""

import json
import logging

from sqlalchemy.ext.asyncio import AsyncSession

from ..ai.coach import GameCoach
from ..ai.video_processor import VideoProcessor
from ..models.clip import Clip, ClipAnalysis

logger = logging.getLogger(__name__)


async def analyze_clip(clip: Clip, db: AsyncSession) -> ClipAnalysis:
    """
    Full analysis pipeline:
    1. Extract key frames from the video
    2. Send frames + metadata to the AI coach
    3. Store structured feedback in the database
    """
    logger.info("Starting analysis for clip %s (%s)", clip.id, clip.game)

    # Step 1: Process video — extract frames and metadata
    processor = VideoProcessor()
    video_data = processor.process(clip.file_path)
    clip.duration_seconds = video_data["duration_seconds"]

    # Step 2: Get AI analysis
    coach = GameCoach(game=clip.game)
    feedback = await coach.analyze(
        frames=video_data["frames"],
        duration=video_data["duration_seconds"],
        game=clip.game,
        metadata={
            "title": clip.title,
            "description": clip.description,
        },
    )

    # Step 3: Store analysis
    analysis = ClipAnalysis(
        clip_id=clip.id,
        overall_score=feedback["overall_score"],
        aim_score=feedback["aim_score"],
        positioning_score=feedback["positioning_score"],
        utility_score=feedback["utility_score"],
        game_sense_score=feedback["game_sense_score"],
        crosshair_placement_score=feedback["crosshair_placement_score"],
        summary=feedback["summary"],
        mistakes=json.dumps(feedback["mistakes"]),
        improvements=json.dumps(feedback["improvements"]),
        pro_comparison=feedback["pro_comparison"],
        key_moments=json.dumps(feedback["key_moments"]),
    )
    db.add(analysis)
    clip.status = "analyzed"
    await db.commit()
    await db.refresh(analysis)

    logger.info("Analysis complete for clip %s — score: %d", clip.id, analysis.overall_score)
    return analysis
