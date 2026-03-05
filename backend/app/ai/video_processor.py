"""
Video processing — extract key frames and metadata from gameplay clips.
Uses OpenCV to pull frames at regular intervals and detect action moments.
"""

import base64
import logging
import os
from io import BytesIO

logger = logging.getLogger(__name__)

try:
    import cv2
    import numpy as np

    CV2_AVAILABLE = True
except ImportError:
    CV2_AVAILABLE = False
    logger.warning("OpenCV not installed — video processing will use fallback mode")


class VideoProcessor:
    """Extract frames and metadata from gameplay video files."""

    # Max frames to extract per clip (controls API cost)
    MAX_FRAMES = 20
    # Interval between frames in seconds (if video is long)
    DEFAULT_INTERVAL = 5

    def process(self, file_path: str) -> dict:
        """
        Process a video file and return extracted data.

        Returns:
            {
                "duration_seconds": int,
                "frames": list[str],  # base64-encoded JPEG frames
                "fps": float,
                "resolution": (width, height),
            }
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Video not found: {file_path}")

        if not CV2_AVAILABLE:
            return self._fallback_process(file_path)

        return self._cv2_process(file_path)

    def _cv2_process(self, file_path: str) -> dict:
        cap = cv2.VideoCapture(file_path)
        if not cap.isOpened():
            raise ValueError(f"Could not open video: {file_path}")

        fps = cap.get(cv2.CAP_PROP_FPS) or 30
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        duration = int(total_frames / fps)
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

        # Calculate which frames to extract
        interval = max(1, duration // self.MAX_FRAMES)
        frame_indices = [int(i * interval * fps) for i in range(self.MAX_FRAMES)]
        frame_indices = [f for f in frame_indices if f < total_frames]

        frames = []
        for idx in frame_indices:
            cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ret, frame = cap.read()
            if not ret:
                continue

            # Resize for efficiency (720p max)
            if width > 1280:
                scale = 1280 / width
                frame = cv2.resize(frame, (1280, int(height * scale)))

            # Encode as JPEG
            _, buffer = cv2.imencode(".jpg", frame, [cv2.IMWRITE_JPEG_QUALITY, 80])
            b64 = base64.b64encode(buffer).decode("utf-8")
            frames.append(b64)

        cap.release()
        logger.info(
            "Extracted %d frames from %s (duration: %ds, %.0ffps, %dx%d)",
            len(frames), file_path, duration, fps, width, height,
        )

        return {
            "duration_seconds": duration,
            "frames": frames,
            "fps": fps,
            "resolution": (width, height),
        }

    def _fallback_process(self, file_path: str) -> dict:
        """Fallback when OpenCV is not available — returns file info only."""
        file_size = os.path.getsize(file_path)
        # Rough duration estimate: ~1MB per 10 seconds of gameplay footage
        estimated_duration = max(10, int(file_size / (1024 * 1024) * 10))

        logger.warning(
            "Using fallback processing (no OpenCV). Estimated duration: %ds", estimated_duration
        )

        return {
            "duration_seconds": estimated_duration,
            "frames": [],
            "fps": 0,
            "resolution": (0, 0),
        }
