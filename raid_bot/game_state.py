"""
Game state detection for Raid Shadow Legends.
Uses pixel-color sampling to determine the current screen/state.
"""

import logging
from enum import Enum, auto
from typing import Optional

from .adb_controller import ADBController
from .config import COLORS

logger = logging.getLogger(__name__)


class GameState(Enum):
    UNKNOWN = auto()
    MAIN_MENU = auto()
    CAMPAIGN_MAP = auto()
    STAGE_SELECT = auto()
    CHAMPION_SELECT = auto()
    BATTLE_IN_PROGRESS = auto()
    VICTORY = auto()
    DEFEAT = auto()
    ENERGY_DIALOG = auto()
    LOADING = auto()
    DISCONNECTED = auto()


class StateDetector:
    """Detects the current game state by sampling screen pixels."""

    def __init__(self, adb: ADBController):
        self.adb = adb

    def detect(self) -> GameState:
        """
        Take a screenshot and classify the current game state.
        Uses color checks at known pixel positions.
        """
        img = self.adb.screenshot()
        if img is None:
            return GameState.DISCONNECTED

        # Check for energy refill dialog (highest priority — it blocks input)
        if self._check_color(img, "energy_dialog"):
            logger.info("State: ENERGY_DIALOG")
            return GameState.ENERGY_DIALOG

        # Check for victory screen
        if self._check_color(img, "battle_end_indicator"):
            logger.info("State: VICTORY")
            return GameState.VICTORY

        # Check for defeat screen
        if self._check_color(img, "defeat_indicator"):
            logger.info("State: DEFEAT")
            return GameState.DEFEAT

        # Check for main menu
        if self._check_color(img, "main_menu"):
            logger.info("State: MAIN_MENU")
            return GameState.MAIN_MENU

        # If none matched, state is unknown (could be loading or in-battle)
        logger.debug("State: UNKNOWN")
        return GameState.UNKNOWN

    def wait_for_state(
        self,
        target: GameState,
        timeout: float = 60,
        poll_interval: float = 2,
    ) -> bool:
        """Block until the target state is detected or timeout expires."""
        import time

        start = time.time()
        while time.time() - start < timeout:
            if self.detect() == target:
                return True
            time.sleep(poll_interval)
        logger.warning(
            "Timed out waiting for state %s after %.0fs", target.name, timeout
        )
        return False

    def wait_for_any_state(
        self,
        targets: list,
        timeout: float = 60,
        poll_interval: float = 2,
    ) -> Optional[GameState]:
        """Block until any of the target states is detected."""
        import time

        start = time.time()
        while time.time() - start < timeout:
            state = self.detect()
            if state in targets:
                return state
            time.sleep(poll_interval)
        logger.warning("Timed out waiting for states %s", targets)
        return None

    @staticmethod
    def _check_color(img, color_key: str) -> bool:
        """Check if a pixel in the image matches the expected color."""
        if color_key not in COLORS:
            return False
        spec = COLORS[color_key]
        x, y = spec["pos"]
        expected = spec["color"]
        tolerance = spec.get("tolerance", 30)

        if x >= img.size[0] or y >= img.size[1]:
            return False

        pixel = img.getpixel((x, y))[:3]
        return all(abs(a - e) <= tolerance for a, e in zip(pixel, expected))
