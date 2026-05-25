"""src/config/config_base.py — 配置数据类定义."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class TelegramConfig:
    bot_token: str = ""


@dataclass
class MaimConfig:
    host: str = "127.0.0.1"
    port: int = 18001
    api_key: str = "tg-adapter-key-001"
    use_wss: bool = False
    platform: str = "telegram"


@dataclass
class FilterConfig:
    group_whitelist: List[str] = field(default_factory=list)
    group_blacklist: List[str] = field(default_factory=list)
    user_blacklist: List[str] = field(default_factory=list)


@dataclass
class LoggingConfig:
    level: str = "INFO"


@dataclass
class BaseConfig:
    telegram: TelegramConfig = field(default_factory=TelegramConfig)
    maim_message: MaimConfig = field(default_factory=MaimConfig)
    filter: FilterConfig = field(default_factory=FilterConfig)
    logging: LoggingConfig = field(default_factory=LoggingConfig)

    @classmethod
    def from_dict(cls, d: dict) -> BaseConfig:
        return cls(
            telegram=TelegramConfig(**d.get("telegram", {})),
            maim_message=MaimConfig(**d.get("maim_message", {})),
            filter=FilterConfig(**d.get("filter", {})),
            logging=LoggingConfig(**d.get("logging", {})),
        )
