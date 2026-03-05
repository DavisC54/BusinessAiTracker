#!/usr/bin/env python3
"""
Raid Shadow Legends Autoplay Bot
=================================
Automates campaign/dungeon farming in Raid Shadow Legends running on
BlueStacks or LDPlayer via ADB.

Usage:
    python -m raid_bot.main [--port PORT] [--battles N] [--no-refill] [--debug]

Prerequisites:
    1. BlueStacks or LDPlayer running with Raid open
    2. ADB enabled in emulator settings
    3. `adb` on your PATH (comes with Android SDK platform-tools)
    4. `pip install Pillow`
"""

import argparse
import logging
import sys

from .adb_controller import ADBController
from .bot import RaidBot
from .config import ADB_HOST, ADB_PORT, MAX_BATTLES


def parse_args():
    parser = argparse.ArgumentParser(
        description="Raid Shadow Legends autoplay bot via ADB"
    )
    parser.add_argument(
        "--host",
        default=ADB_HOST,
        help=f"ADB host address (default: {ADB_HOST})",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=ADB_PORT,
        help=f"ADB port (default: {ADB_PORT}). "
        "BlueStacks: 5555, LDPlayer: 5555/5556",
    )
    parser.add_argument(
        "--battles",
        type=int,
        default=MAX_BATTLES,
        help=f"Max battles to run (default: {MAX_BATTLES}, 0=unlimited)",
    )
    parser.add_argument(
        "--no-refill",
        action="store_true",
        help="Disable automatic energy refills",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging and screenshot saving",
    )
    parser.add_argument(
        "--screenshots",
        action="store_true",
        help="Save screenshots on state changes",
    )
    return parser.parse_args()


def setup_logging(debug: bool = False):
    level = logging.DEBUG if debug else logging.INFO
    fmt = "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    logging.basicConfig(level=level, format=fmt)

    # Also log to file
    from .config import LOG_FILE

    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setLevel(level)
    file_handler.setFormatter(logging.Formatter(fmt))
    logging.getLogger().addHandler(file_handler)


def main():
    args = parse_args()
    setup_logging(debug=args.debug)

    logger = logging.getLogger(__name__)

    # Apply CLI overrides to config
    import raid_bot.config as cfg

    if args.battles != cfg.MAX_BATTLES:
        cfg.MAX_BATTLES = args.battles
    if args.no_refill:
        cfg.AUTO_REFILL_ENERGY = False
    if args.screenshots or args.debug:
        cfg.SAVE_SCREENSHOTS = True

    # Connect to emulator
    logger.info("Connecting to emulator at %s:%d ...", args.host, args.port)
    adb = ADBController(host=args.host, port=args.port)

    if not adb.connect():
        logger.error(
            "Could not connect to ADB device at %s:%d.\n"
            "Make sure your emulator is running and ADB is enabled.\n"
            "  BlueStacks: Settings → Advanced → Enable ADB\n"
            "  LDPlayer:   Settings → Other → ADB debugging",
            args.host,
            args.port,
        )
        sys.exit(1)

    if not adb.is_connected():
        logger.error("Device connected but not responding.")
        sys.exit(1)

    logger.info("Connected! Starting bot...")
    logger.info(
        "IMPORTANT: Make sure Raid is open and you are on the stage "
        "you want to farm (with the Replay/Battle button visible)."
    )
    logger.info("Press Ctrl+C to stop the bot at any time.\n")

    bot = RaidBot(adb)
    try:
        bot.start()
    finally:
        adb.disconnect()


if __name__ == "__main__":
    main()
