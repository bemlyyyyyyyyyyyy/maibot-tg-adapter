#!/usr/bin/env python3
"""MaiBot TG Adapter — Entrypoint.

Usage:  python main.py
        python main.py -c /path/to/config.toml
        python main.py --debug
"""

import asyncio
import argparse
import sys

from src.config.config import load_config, CONFIG_PATH
from src.config.config_base import BaseConfig
from src.logger import setup_logging, LOG_DIR
from src.adapter import TGMaiBotAdapter


async def main() -> None:
    parser = argparse.ArgumentParser(description="MaiBot TG Adapter")
    parser.add_argument("-c", "--config", default=None, help="Config file path")
    parser.add_argument("-d", "--debug", action="store_true", help="Enable DEBUG logging")
    parser.add_argument("-v", "--version", action="store_true", help="Show version")
    args = parser.parse_args()

    if args.version:
        from src import __version__
        print(f"maibot-tg-adapter v{__version__}")
        return

    # Load config (allows -c override)
    if args.config:
        import src.config.config as cfg_mod
        cfg_mod.CONFIG_PATH = __import__("pathlib").Path(args.config)
    cfg = load_config()

    log = setup_logging("DEBUG" if args.debug else cfg.get("logging", {}).get("level", "INFO"))

    log.info("=" * 55)
    log.info("  MaiBot TG Adapter")
    log.info(f"  Config:     {CONFIG_PATH}")
    log.info(f"  TG Token:   {cfg['telegram']['bot_token'][:10]}...")
    log.info(f"  MaiBot:     {cfg['maim_message']['host']}:{cfg['maim_message']['port']}")
    log.info(f"  Group WL:   {cfg['filter']['group_whitelist'] or '-'}")
    log.info(f"  Group BL:   {cfg['filter']['group_blacklist'] or '-'}")
    log.info(f"  User  BL:   {cfg['filter']['user_blacklist'] or '-'}")
    log.info(f"  Logs:       {LOG_DIR}")
    log.info("=" * 55)

    if not cfg["telegram"]["bot_token"]:
        log.error("bot_token is empty — edit config.toml first!")
        sys.exit(1)

    adapter = TGMaiBotAdapter(cfg)
    try:
        await adapter.start()
    except KeyboardInterrupt:
        log.info("Shutting down...")
    except Exception:
        log.exception("Fatal error")
    finally:
        await adapter.stop()


if __name__ == "__main__":
    asyncio.run(main())
