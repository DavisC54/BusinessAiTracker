"""
AI Game Coach — sends gameplay frames to an LLM for analysis and coaching feedback.
Supports OpenAI (GPT-4o vision) and Anthropic (Claude) as providers.
"""

import json
import logging
from typing import Optional

from ..core.config import get_settings
from .prompts import ANALYSIS_PROMPT, FRAMES_WITH_IMAGES, FRAMES_WITHOUT_IMAGES, SYSTEM_PROMPT

logger = logging.getLogger(__name__)
settings = get_settings()


class GameCoach:
    """AI-powered game coaching via LLM vision models."""

    def __init__(self, game: str = "valorant"):
        self.game = game

    async def analyze(
        self,
        frames: list[str],
        duration: int,
        game: str,
        metadata: Optional[dict] = None,
    ) -> dict:
        """
        Send frames to the AI model and get structured coaching feedback.

        Args:
            frames: List of base64-encoded JPEG frames
            duration: Video duration in seconds
            game: Game identifier (e.g. "valorant", "cs2")
            metadata: Additional clip info (title, description)

        Returns:
            Structured feedback dict matching the ClipAnalysis schema.
        """
        metadata = metadata or {}

        if frames:
            frames_instruction = FRAMES_WITH_IMAGES.format(count=len(frames))
        else:
            frames_instruction = FRAMES_WITHOUT_IMAGES.format(game=game)

        user_prompt = ANALYSIS_PROMPT.format(
            game=game,
            duration=duration,
            title=metadata.get("title", "Untitled"),
            description=metadata.get("description", "No description"),
            frames_instruction=frames_instruction,
        )

        provider = settings.AI_PROVIDER

        if provider == "anthropic":
            return await self._call_anthropic(user_prompt, frames)
        else:
            return await self._call_openai(user_prompt, frames)

    async def _call_openai(self, prompt: str, frames: list[str]) -> dict:
        """Call OpenAI GPT-4o with vision."""
        from openai import AsyncOpenAI

        client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)

        # Build message content with frames
        content = []
        content.append({"type": "text", "text": prompt})

        for i, frame_b64 in enumerate(frames[:20]):
            content.append({
                "type": "image_url",
                "image_url": {
                    "url": f"data:image/jpeg;base64,{frame_b64}",
                    "detail": "low",  # Use low detail to reduce cost
                },
            })

        response = await client.chat.completions.create(
            model=settings.AI_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": content},
            ],
            response_format={"type": "json_object"},
            max_tokens=4096,
        )

        return self._parse_response(response.choices[0].message.content)

    async def _call_anthropic(self, prompt: str, frames: list[str]) -> dict:
        """Call Anthropic Claude with vision."""
        import anthropic

        client = anthropic.AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

        # Build content blocks
        content = []
        for frame_b64 in frames[:20]:
            content.append({
                "type": "image",
                "source": {
                    "type": "base64",
                    "media_type": "image/jpeg",
                    "data": frame_b64,
                },
            })
        content.append({"type": "text", "text": prompt})

        response = await client.messages.create(
            model=settings.AI_MODEL,
            system=SYSTEM_PROMPT,
            messages=[{"role": "user", "content": content}],
            max_tokens=4096,
        )

        return self._parse_response(response.content[0].text)

    def _parse_response(self, raw: str) -> dict:
        """Parse the LLM response into a structured feedback dict."""
        try:
            # Try to extract JSON from the response
            raw = raw.strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]

            data = json.loads(raw)

            # Validate required fields with defaults
            return {
                "overall_score": int(data.get("overall_score", 50)),
                "aim_score": int(data.get("aim_score", 50)),
                "positioning_score": int(data.get("positioning_score", 50)),
                "utility_score": int(data.get("utility_score", 50)),
                "game_sense_score": int(data.get("game_sense_score", 50)),
                "crosshair_placement_score": int(data.get("crosshair_placement_score", 50)),
                "summary": str(data.get("summary", "Analysis complete.")),
                "mistakes": data.get("mistakes", []),
                "improvements": data.get("improvements", []),
                "pro_comparison": str(data.get("pro_comparison", "")),
                "key_moments": data.get("key_moments", []),
            }
        except (json.JSONDecodeError, ValueError) as e:
            logger.error("Failed to parse AI response: %s\nRaw: %s", e, raw[:500])
            return self._default_response()

    @staticmethod
    def _default_response() -> dict:
        return {
            "overall_score": 0,
            "aim_score": 0,
            "positioning_score": 0,
            "utility_score": 0,
            "game_sense_score": 0,
            "crosshair_placement_score": 0,
            "summary": "Analysis could not be completed. Please try again.",
            "mistakes": [],
            "improvements": [],
            "pro_comparison": "",
            "key_moments": [],
        }
