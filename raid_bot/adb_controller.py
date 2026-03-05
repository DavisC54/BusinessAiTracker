"""
ADB controller for interacting with Android emulators (BlueStacks / LDPlayer).
Handles device connection, taps, swipes, screenshots, and pixel color reads.
"""

import logging
import os
import random
import subprocess
import time
from io import BytesIO
from typing import Optional

from PIL import Image

logger = logging.getLogger(__name__)


class ADBController:
    """Thin wrapper around ADB shell commands for emulator automation."""

    def __init__(self, host: str = "127.0.0.1", port: int = 5555):
        self.device = f"{host}:{port}"
        self._connected = False

    # ── Connection ────────────────────────────────────────────────

    def connect(self) -> bool:
        """Connect to the ADB device. Returns True on success."""
        result = self._run_adb("connect", self.device)
        if "connected" in result.lower():
            self._connected = True
            logger.info("Connected to %s", self.device)
            return True
        logger.error("Failed to connect to %s: %s", self.device, result)
        return False

    def disconnect(self):
        """Disconnect from the device."""
        self._run_adb("disconnect", self.device)
        self._connected = False
        logger.info("Disconnected from %s", self.device)

    def is_connected(self) -> bool:
        """Check if the device is still reachable."""
        result = self._run_adb("devices")
        return self.device in result and "device" in result

    # ── Input ─────────────────────────────────────────────────────

    def tap(self, x: int, y: int, randomize: int = 5):
        """Tap at (x, y) with optional random offset to seem more human."""
        rx = x + random.randint(-randomize, randomize)
        ry = y + random.randint(-randomize, randomize)
        self._shell(f"input tap {rx} {ry}")
        logger.debug("Tap (%d, %d) -> (%d, %d)", x, y, rx, ry)

    def swipe(self, x1: int, y1: int, x2: int, y2: int, duration_ms: int = 300):
        """Swipe from (x1,y1) to (x2,y2)."""
        self._shell(f"input swipe {x1} {y1} {x2} {y2} {duration_ms}")
        logger.debug("Swipe (%d,%d)->(%d,%d) %dms", x1, y1, x2, y2, duration_ms)

    def long_press(self, x: int, y: int, duration_ms: int = 1000):
        """Long-press at (x, y)."""
        self.swipe(x, y, x, y, duration_ms)

    def key_event(self, keycode: int):
        """Send a key event (e.g. 4=Back, 3=Home)."""
        self._shell(f"input keyevent {keycode}")
        logger.debug("Key event %d", keycode)

    def press_back(self):
        self.key_event(4)

    def press_home(self):
        self.key_event(3)

    # ── Screen capture ────────────────────────────────────────────

    def screenshot(self) -> Optional[Image.Image]:
        """Capture a screenshot and return as a PIL Image."""
        try:
            raw = subprocess.run(
                ["adb", "-s", self.device, "exec-out", "screencap", "-p"],
                capture_output=True,
                timeout=10,
            )
            if raw.returncode == 0 and raw.stdout:
                return Image.open(BytesIO(raw.stdout))
        except Exception as e:
            logger.warning("Screenshot failed: %s", e)
        return None

    def save_screenshot(self, path: str) -> bool:
        """Capture and save a screenshot to disk."""
        img = self.screenshot()
        if img:
            os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
            img.save(path)
            return True
        return False

    def get_pixel_color(self, x: int, y: int) -> Optional[tuple]:
        """Get the (R, G, B) color of a single pixel on screen."""
        img = self.screenshot()
        if img is None:
            return None
        if img.size[0] > 0 and img.size[1] > 0:
            # Ensure coordinates are within bounds
            x = min(x, img.size[0] - 1)
            y = min(y, img.size[1] - 1)
            pixel = img.getpixel((x, y))
            return pixel[:3]  # (R, G, B)
        return None

    def color_matches(
        self, x: int, y: int, expected: tuple, tolerance: int = 30
    ) -> bool:
        """Check if the pixel at (x,y) is close to the expected color."""
        actual = self.get_pixel_color(x, y)
        if actual is None:
            return False
        return all(abs(a - e) <= tolerance for a, e in zip(actual, expected))

    # ── App management ────────────────────────────────────────────

    def launch_app(self, package: str, activity: str = ""):
        """Launch an app by package name."""
        if activity:
            self._shell(f"am start -n {package}/{activity}")
        else:
            self._shell(
                f"monkey -p {package} -c android.intent.category.LAUNCHER 1"
            )
        logger.info("Launched %s", package)

    def is_app_running(self, package: str) -> bool:
        """Check if an app is currently in the foreground."""
        result = self._shell("dumpsys window | grep mCurrentFocus")
        return package in result

    def force_stop_app(self, package: str):
        """Force-stop an app."""
        self._shell(f"am force-stop {package}")
        logger.info("Force-stopped %s", package)

    # ── Internal helpers ──────────────────────────────────────────

    def _shell(self, cmd: str) -> str:
        return self._run_adb("-s", self.device, "shell", cmd)

    @staticmethod
    def _run_adb(*args: str) -> str:
        try:
            result = subprocess.run(
                ["adb", *args],
                capture_output=True,
                text=True,
                timeout=15,
            )
            return result.stdout.strip()
        except FileNotFoundError:
            logger.error(
                "ADB not found. Install Android SDK platform-tools and add to PATH."
            )
            return ""
        except subprocess.TimeoutExpired:
            logger.warning("ADB command timed out: adb %s", " ".join(args))
            return ""
