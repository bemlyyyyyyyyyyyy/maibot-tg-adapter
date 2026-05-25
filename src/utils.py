"""src/utils.py — 公共工具：访问控制."""

from __future__ import annotations

import logging
from typing import Set

logger = logging.getLogger("tg-adapter")


class AccessControl:
    """群组白名单/黑名单 + 全局用户黑名单."""

    def __init__(self, cfg: dict):
        self.group_wl: Set[str] = set()
        self.group_bl: Set[str] = set()
        self.user_bl: Set[str] = set()
        self._has_group_wl = False
        self.reload(cfg)

    def reload(self, cfg: dict) -> None:
        f = cfg.get("filter", {})
        self.group_wl = set(str(x) for x in f.get("group_whitelist", []))
        self.group_bl = set(str(x) for x in f.get("group_blacklist", []))
        self.user_bl = set(str(x) for x in f.get("user_blacklist", []))
        self._has_group_wl = bool(self.group_wl)

    def check(self, user_id: str = "", group_id: str = "") -> bool:
        if user_id and user_id in self.user_bl:
            logger.debug(f"Deny (global user BL): {user_id}")
            return False
        if group_id:
            if self._has_group_wl:
                if group_id not in self.group_wl:
                    logger.debug(f"Deny (group WL): {group_id}")
                    return False
            elif group_id in self.group_bl:
                logger.debug(f"Deny (group BL): {group_id}")
                return False
        return True
