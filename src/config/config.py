"""src/config/config.py — TOML 配置加载与热重载."""

from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Any, Dict

if sys.version_info >= (3, 11):
    import tomllib
else:
    import tomli as tomllib

from .official_configs import DEFAULT_CONFIG, TEMPLATE_CONFIG_TOML

CONFIG_PATH = Path(__file__).parent.parent.parent / "config.toml"


def _deep_merge(base: dict, override: dict) -> dict:
    for k, v in override.items():
        if isinstance(v, dict) and k in base and isinstance(base[k], dict):
            base[k] = _deep_merge(base[k], v)
        else:
            base[k] = v
    return base


def load_config() -> dict:
    logger = logging.getLogger("tg-adapter")
    if not CONFIG_PATH.exists():
        CONFIG_PATH.parent.mkdir(parents=True, exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            f.write(TEMPLATE_CONFIG_TOML)
        logger.info(f"Created default config: {CONFIG_PATH}")
        return dict(DEFAULT_CONFIG)

    with open(CONFIG_PATH, "rb") as f:
        user_cfg = tomllib.load(f)
    return _deep_merge(dict(DEFAULT_CONFIG), user_cfg)


def get_config_mtime() -> float:
    return CONFIG_PATH.stat().st_mtime if CONFIG_PATH.exists() else 0
