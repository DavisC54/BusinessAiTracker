"""
Clip routes — upload, list, get, delete, and trigger analysis.
"""

import os
import uuid

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from ...core.config import get_settings
from ...core.database import get_db
from ...models.clip import Clip
from ...models.user import User
from ...schemas.clip import AnalysisSummary, ClipResponse
from ...services.analysis_service import analyze_clip
from ..deps import get_current_user

router = APIRouter(prefix="/clips", tags=["clips"])
settings = get_settings()

FREE_CLIP_LIMIT = 3  # Free users can upload 3 clips per month


@router.post("/upload", response_model=ClipResponse, status_code=status.HTTP_201_CREATED)
async def upload_clip(
    title: str = Form(...),
    description: str = Form(""),
    game: str = Form("valorant"),
    file: UploadFile = File(...),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Check file extension
    ext = os.path.splitext(file.filename or "")[1].lower()
    if ext not in settings.allowed_extensions_list:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file type. Allowed: {settings.ALLOWED_VIDEO_EXTENSIONS}",
        )

    # Check clip limit for free users
    if not user.is_pro:
        result = await db.execute(
            select(Clip).where(Clip.user_id == user.id)
        )
        clip_count = len(result.scalars().all())
        if clip_count >= FREE_CLIP_LIMIT:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail=f"Free users can upload up to {FREE_CLIP_LIMIT} clips. Upgrade to Pro for unlimited.",
            )

    # Save file
    file_id = str(uuid.uuid4())
    file_path = os.path.join(settings.UPLOAD_DIR, user.id, f"{file_id}{ext}")
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    content = await file.read()
    file_size_mb = len(content) / (1024 * 1024)

    if file_size_mb > settings.MAX_UPLOAD_SIZE_MB:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail=f"File too large. Max: {settings.MAX_UPLOAD_SIZE_MB}MB",
        )

    with open(file_path, "wb") as f:
        f.write(content)

    clip = Clip(
        user_id=user.id,
        title=title,
        description=description,
        game=game,
        file_path=file_path,
        file_size_mb=round(file_size_mb, 2),
        status="uploaded",
    )
    db.add(clip)
    await db.commit()
    await db.refresh(clip)

    return clip


@router.get("", response_model=list[ClipResponse])
async def list_clips(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Clip)
        .where(Clip.user_id == user.id)
        .options(selectinload(Clip.analysis))
        .order_by(Clip.created_at.desc())
    )
    return result.scalars().all()


@router.get("/summary", response_model=AnalysisSummary)
async def get_summary(
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Clip)
        .where(Clip.user_id == user.id, Clip.status == "analyzed")
        .options(selectinload(Clip.analysis))
        .order_by(Clip.created_at.desc())
    )
    clips = result.scalars().all()

    if not clips:
        return AnalysisSummary(
            total_clips=0,
            average_score=0.0,
            best_category="N/A",
            worst_category="N/A",
            recent_trend="stable",
        )

    analyses = [c.analysis for c in clips if c.analysis]
    scores = [a.overall_score for a in analyses]
    avg = sum(scores) / len(scores) if scores else 0.0

    # Find best/worst categories across all analyses
    categories = {
        "aim": sum(a.aim_score for a in analyses) / len(analyses),
        "positioning": sum(a.positioning_score for a in analyses) / len(analyses),
        "utility": sum(a.utility_score for a in analyses) / len(analyses),
        "game_sense": sum(a.game_sense_score for a in analyses) / len(analyses),
        "crosshair_placement": sum(a.crosshair_placement_score for a in analyses) / len(analyses),
    }
    best = max(categories, key=categories.get)
    worst = min(categories, key=categories.get)

    # Trend: compare last 3 vs previous 3
    trend = "stable"
    if len(scores) >= 6:
        recent = sum(scores[:3]) / 3
        previous = sum(scores[3:6]) / 3
        if recent > previous + 5:
            trend = "improving"
        elif recent < previous - 5:
            trend = "declining"

    return AnalysisSummary(
        total_clips=len(clips),
        average_score=round(avg, 1),
        best_category=best,
        worst_category=worst,
        recent_trend=trend,
    )


@router.get("/{clip_id}", response_model=ClipResponse)
async def get_clip(
    clip_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Clip)
        .where(Clip.id == clip_id, Clip.user_id == user.id)
        .options(selectinload(Clip.analysis))
    )
    clip = result.scalar_one_or_none()
    if not clip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clip not found")
    return clip


@router.post("/{clip_id}/analyze", response_model=ClipResponse)
async def trigger_analysis(
    clip_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Clip)
        .where(Clip.id == clip_id, Clip.user_id == user.id)
        .options(selectinload(Clip.analysis))
    )
    clip = result.scalar_one_or_none()
    if not clip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clip not found")

    if clip.status == "processing":
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Analysis already in progress")

    clip.status = "processing"
    await db.commit()

    try:
        await analyze_clip(clip, db)
    except Exception as e:
        clip.status = "failed"
        await db.commit()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}",
        )

    await db.refresh(clip, ["analysis"])
    return clip


@router.delete("/{clip_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_clip(
    clip_id: str,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Clip).where(Clip.id == clip_id, Clip.user_id == user.id)
    )
    clip = result.scalar_one_or_none()
    if not clip:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Clip not found")

    # Delete file from disk
    if os.path.exists(clip.file_path):
        os.remove(clip.file_path)

    await db.delete(clip)
    await db.commit()
