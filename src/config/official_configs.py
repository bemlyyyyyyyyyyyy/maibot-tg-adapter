"""src/config/official_configs.py — 默认配置常量."""

from __future__ import annotations

from typing import Any, Dict

DEFAULT_CONFIG: Dict[str, Any] = {
    "telegram": {
        "bot_token": "",
    },
    "maim_message": {
        "host": "127.0.0.1",
        "port": 18001,
        "api_key": "tg-adapter-key-001",
        "use_wss": False,
        "platform": "telegram",
    },
    "filter": {
        "group_whitelist": [],
        "group_blacklist": [],
        "user_blacklist": [],
    },
    "logging": {
        "level": "INFO",
    },
}

TEMPLATE_CONFIG_TOML = """\
# MaiBot TG Adapter Configuration
# 编辑后保存即可热重载，无需重启

[telegram]
bot_token = ""

[maim_message]
host = "127.0.0.1"
port = 18001
api_key = "tg-adapter-key-001"
use_wss = false
platform = "telegram"

[filter]
group_whitelist = []
group_blacklist = []
user_blacklist = []

[logging]
level = "INFO"
"""
