"""
Configuration for the Raid Shadow Legends autoplay bot.
Adjust coordinates and timings to match your emulator resolution.
Default values target 1280x720 resolution.
"""

# ADB connection
ADB_HOST = "127.0.0.1"
ADB_PORT = 5555  # BlueStacks default; LDPlayer often uses 5555 or 5556

# Emulator screen resolution (used for coordinate scaling)
SCREEN_WIDTH = 1280
SCREEN_HEIGHT = 720

# ── Timing (seconds) ──────────────────────────────────────────────
BATTLE_TIMEOUT = 300        # Max wait for a single battle to finish
REPLAY_CHECK_INTERVAL = 3   # How often to check if battle ended
LOAD_SCREEN_WAIT = 5        # Wait after tapping through load screens
TAP_DELAY = 0.8             # Delay between consecutive taps
LONG_TAP_DELAY = 2.0        # Delay after important actions
ENERGY_REFILL_WAIT = 3      # Wait after energy refill dialog

# ── Energy management ─────────────────────────────────────────────
AUTO_REFILL_ENERGY = True   # Automatically use energy refills
MAX_ENERGY_REFILLS = 5      # Max refills per session (0 = unlimited)

# ── Battle loop ───────────────────────────────────────────────────
MAX_BATTLES = 50            # Max battles per session (0 = unlimited)
TARGET_CAMPAIGN_STAGE = ""  # e.g. "12-3" or "12-6" — empty = replay current

# ── UI coordinates (x, y) for 1280x720 ───────────────────────────
# These are reference coordinates; adjust for your emulator/resolution.
COORDS = {
    # Main menu
    "campaign_button":      (320, 430),
    "arena_button":         (640, 430),
    "dungeons_button":      (960, 430),

    # Campaign
    "battle_button":        (1140, 650),   # "Battle" / "Start" on stage screen
    "replay_button":        (1140, 650),   # "Replay" after battle ends
    "auto_toggle":          (100, 650),    # Auto-battle toggle
    "speed_toggle":         (200, 650),    # 2x speed toggle

    # Battle results
    "victory_tap":          (640, 600),    # Tap to continue after victory
    "defeat_tap":           (640, 600),    # Tap to continue after defeat

    # Energy refill dialog
    "energy_refill_yes":    (740, 470),    # "Yes" on energy refill popup
    "energy_refill_no":     (540, 470),    # "No" on energy refill popup
    "energy_close":         (640, 360),    # Close if out of refills

    # Multi-battle (Raid's built-in multi-battle button)
    "multi_battle_button":  (1000, 650),
    "multi_battle_start":   (640, 520),

    # Generic close / back
    "close_popup":          (1230, 50),
    "back_button":          (50, 30),
}

# ── Color-based detection (R, G, B) + tolerance ──────────────────
# Sample pixel colors at specific points to detect game state.
COLORS = {
    "battle_end_indicator": {
        "pos": (640, 200),
        "color": (255, 215, 0),   # Gold text area on victory screen
        "tolerance": 40,
    },
    "defeat_indicator": {
        "pos": (640, 200),
        "color": (180, 30, 30),   # Red text area on defeat screen
        "tolerance": 40,
    },
    "energy_dialog": {
        "pos": (640, 300),
        "color": (50, 50, 80),    # Dark dialog overlay
        "tolerance": 30,
    },
    "main_menu": {
        "pos": (640, 700),
        "color": (20, 20, 40),    # Dark bottom bar on main menu
        "tolerance": 30,
    },
}

# ── Logging ───────────────────────────────────────────────────────
LOG_FILE = "raid_bot.log"
SCREENSHOT_DIR = "screenshots"
SAVE_SCREENSHOTS = False  # Save screenshots on state changes (debug)
