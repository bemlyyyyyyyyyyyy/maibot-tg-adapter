"""src/mmc_com_layer.py — MaiBot WebSocket 通信层."""

from __future__ import annotations

import logging
from typing import Callable, Optional

from maim_message import WebSocketClient, create_client_config

logger = logging.getLogger("tg-adapter")


class MMCComLayer:
    """封装与 MaiBot API Server 的 WebSocket 通信."""

    def __init__(self, cfg: dict):
        mm = cfg["maim_message"]
        self._client = WebSocketClient(
            create_client_config(
                url=f"{'wss' if mm['use_wss'] else 'ws'}://{mm['host']}:{mm['port']}",
                api_key=mm["api_key"],
                platform=mm["platform"],
            )
        )

    @property
    def client(self) -> WebSocketClient:
        return self._client

    def on_message(self, handler: Callable) -> None:
        """注册 MaiBot → Adapter 的消息回调."""
        self._client.register_message_handler(handler)

    async def connect(self) -> None:
        mm = self._client.config  # type: ignore
        await self._client.connect()
        logger.info(f"MMC connected: {getattr(mm, 'url', '?')}")

    async def disconnect(self) -> None:
        await self._client.disconnect()
        logger.info("MMC disconnected")

    async def send(self, msg) -> None:
        """发送消息到 MaiBot."""
        await self._client.send_message(msg)
