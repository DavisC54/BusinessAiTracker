"""
Main bot logic for Raid Shadow Legends autoplay.
Handles the battle loop: start → fight → collect rewards → replay.
"""

import logging
import os
import time
from datetime import datetime

from .adb_controller import ADBController
from .config import (
    AUTO_REFILL_ENERGY,
    BATTLE_TIMEOUT,
    COORDS,
    ENERGY_REFILL_WAIT,
    LOAD_SCREEN_WAIT,
    LONG_TAP_DELAY,
    MAX_BATTLES,
    MAX_ENERGY_REFILLS,
    REPLAY_CHECK_INTERVAL,
    SAVE_SCREENSHOTS,
    SCREENSHOT_DIR,
    TAP_DELAY,
)
from .game_state import GameState, StateDetector

logger = logging.getLogger(__name__)

RAID_PACKAGE = "com.plarium.raidlegends"


class RaidBot:
    """Autoplay bot for Raid Shadow Legends campaign/dungeon farming."""

    def __init__(self, adb: ADBController):
        self.adb = adb
        self.detector = StateDetector(adb)
        self.battles_completed = 0
        self.victories = 0
        self.defeats = 0
        self.energy_refills_used = 0
        self.running = False

    # ── Public API ────────────────────────────────────────────────

    def start(self):
        """
        Begin the autoplay loop.
        Assumes the game is already open and on the stage/replay screen.
        """
        self.running = True
        logger.info("=== Raid Bot started ===")
        logger.info(
            "Max battles: %s | Auto-refill: %s | Max refills: %d",
            MAX_BATTLES or "unlimited",
            AUTO_REFILL_ENERGY,
            MAX_ENERGY_REFILLS,
        )

        try:
            self._ensure_auto_and_speed()
            while self.running:
                if MAX_BATTLES and self.battles_completed >= MAX_BATTLES:
                    logger.info(
                        "Reached max battles (%d). Stopping.", MAX_BATTLES
                    )
                    break
                self._run_single_battle()
        except KeyboardInterrupt:
            logger.info("Bot interrupted by user.")
        finally:
            self.running = False
            self._print_summary()

    def stop(self):
        """Signal the bot to stop after the current battle."""
        self.running = False
        logger.info("Stop requested — finishing current battle.")

    # ── Battle flow ───────────────────────────────────────────────

    def _run_single_battle(self):
        """Execute one full battle cycle: start → wait → collect → replay."""
        state = self.detector.detect()

        if state == GameState.ENERGY_DIALOG:
            self._handle_energy_dialog()
            return

        # Start / replay the battle
        logger.info(
            "--- Battle #%d starting ---", self.battles_completed + 1
        )
        self._tap("replay_button")
        time.sleep(LONG_TAP_DELAY)

        # Wait for battle to finish
        end_state = self.detector.wait_for_any_state(
            [
                GameState.VICTORY,
                GameState.DEFEAT,
                GameState.ENERGY_DIALOG,
            ],
            timeout=BATTLE_TIMEOUT,
            poll_interval=REPLAY_CHECK_INTERVAL,
        )

        if end_state == GameState.ENERGY_DIALOG:
            self._handle_energy_dialog()
            return

        if end_state == GameState.VICTORY:
            self.victories += 1
            logger.info("Victory!")
            self._maybe_save_screenshot("victory")
        elif end_state == GameState.DEFEAT:
            self.defeats += 1
            logger.warning("Defeat.")
            self._maybe_save_screenshot("defeat")
        else:
            # Timeout or unknown — tap through in case we missed a state
            logger.warning("Battle result unclear — attempting recovery.")
            self._maybe_save_screenshot("unknown")

        self.battles_completed += 1

        # Tap through the results screen(s)
        self._tap_through_results()

    def _tap_through_results(self):
        """Tap past victory/defeat screens and loot popups."""
        for _ in range(4):
            self._tap("victory_tap")
            time.sleep(TAP_DELAY)

        # Extra wait for rewards animation
        time.sleep(LOAD_SCREEN_WAIT)

    def _handle_energy_dialog(self):
        """Handle the energy refill popup."""
        if (
            AUTO_REFILL_ENERGY
            and (MAX_ENERGY_REFILLS == 0 or self.energy_refills_used < MAX_ENERGY_REFILLS)
        ):
            logger.info("Using energy refill (%d used so far).", self.energy_refills_used)
            self._tap("energy_refill_yes")
            self.energy_refills_used += 1
            time.sleep(ENERGY_REFILL_WAIT)
        else:
            logger.info("Declining energy refill.")
            self._tap("energy_refill_no")
            time.sleep(TAP_DELAY)
            # If no refills left, stop the bot
            if not AUTO_REFILL_ENERGY or self.energy_refills_used >= MAX_ENERGY_REFILLS:
                logger.info("Out of energy refills. Stopping bot.")
                self.running = False

    # ── Setup helpers ─────────────────────────────────────────────

    def _ensure_auto_and_speed(self):
        """Tap auto-battle and 2x speed toggles to make sure they're on."""
        logger.info("Ensuring auto-battle and 2x speed are enabled.")
        # These are toggles — tapping once enables, tapping again disables.
        # We tap them at the start; the user should verify visually.
        self._tap("auto_toggle")
        time.sleep(TAP_DELAY)
        self._tap("speed_toggle")
        time.sleep(TAP_DELAY)

    # ── Utility ───────────────────────────────────────────────────

    def _tap(self, coord_name: str):
        """Tap a named coordinate from config."""
        if coord_name not in COORDS:
            logger.error("Unknown coordinate: %s", coord_name)
            return
        x, y = COORDS[coord_name]
        self.adb.tap(x, y)

    def _maybe_save_screenshot(self, label: str):
        """Save a debug screenshot if enabled."""
        if not SAVE_SCREENSHOTS:
            return
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(SCREENSHOT_DIR, f"{label}_{ts}.png")
        self.adb.save_screenshot(path)
        logger.debug("Screenshot saved: %s", path)

    def _print_summary(self):
        """Log a session summary."""
        logger.info("=== Session Summary ===")
        logger.info("Battles completed : %d", self.battles_completed)
        logger.info("Victories          : %d", self.victories)
        logger.info("Defeats            : %d", self.defeats)
        logger.info("Energy refills used: %d", self.energy_refills_used)
        logger.info("=======================")
