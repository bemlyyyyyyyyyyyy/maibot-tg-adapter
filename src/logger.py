"""src/logger.py — 日志配置，旋转文件 (30文件 × 1MB)."""

from __future__ import annotations

import logging
import logging.handlers
from pathlib import Path

LOG_DIR = Path(__file__).parent.parent / "logs"


def _namer(name: str) -> str:
    return name.replace(".log.", ".") + ".log"


def setup_logging(level: str = "INFO") -> logging.Logger:
    LOG_DIR.mkdir(exist_ok=True)

    root = logging.getLogger()
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    root.handlers.clear()

    fmt = logging.Formatter("%(asctime)s [%(name)s] %(levelname)s: %(message)s")

    ch = logging.StreamHandler()
    ch.setLevel(logging.DEBUG)
    ch.setFormatter(fmt)
    root.addHandler(ch)

    fh = logging.handlers.RotatingFileHandler(
        str(LOG_DIR / "adapter.log"),
        maxBytes=1_000_000,
        backupCount=30,
        encoding="utf-8",
    )
    fh.namer = _namer
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(fmt)
    root.addHandler(fh)

    return logging.getLogger("tg-adapter")
