"""src/send_handler.py — 响应发送：MaiBot → Telegram."""

from __future__ import annotations

import json
import logging
from typing import Optional

import aiohttp

logger = logging.getLogger("tg-adapter")


class SendHandler:
    """将 MaiBot 回复转发到 Telegram."""

    def __init__(self, token: str, session: aiohttp.ClientSession):
        self.base = f"https://api.telegram.org/bot{token}"
        self.session = session

    async def _call(self, method: str, **params) -> dict:
        url = f"{self.base}/{method}"
        data = {k: v for k, v in params.items() if v is not None}
        async with self.session.post(url, json=data) as resp:
            result = await resp.json()
            if not result.get("ok"):
                logger.error(f"TG API {method}: {result.get('description', result)}")
            return result

    async def send_message(
        self,
        chat_id: int,
        text: str,
        reply_to: Optional[int] = None,
    ) -> dict:
        return await self._call(
            "sendMessage",
            chat_id=chat_id,
            text=text,
            reply_to_message_id=reply_to,
        )

    async def send_photo(
        self,
        chat_id: int,
        photo: str,
        caption: Optional[str] = None,
        reply_to: Optional[int] = None,
    ) -> dict:
        return await self._call(
            "sendPhoto",
            chat_id=chat_id,
            photo=photo,
            caption=caption,
            reply_to_message_id=reply_to,
        )

    async def get_me(self) -> dict:
        return await self._call("getMe")

    @staticmethod
    def extract_text(segment: dict) -> str:
        """从 maim_message segment 提取纯文本."""
        st = segment.get("type", "")
        data = segment.get("data", "")
        if st == "text":
            return str(data)
        if st == "seglist":
            return "".join(
                s.get("data", "")
                for s in data
                if isinstance(s, dict) and s.get("type") == "text"
            )
        return ""

    async def forward_response(self, data: dict) -> None:
        """解析 MaiBot 回复并发送到 TG."""
        try:
            sender = data.get("message_info", {}).get("sender_info", {})
            gid = sender.get("group_info", {}).get("group_id")
            uid = sender.get("user_info", {}).get("user_id")
            chat_id = int(gid) if gid else (int(uid) if uid else None)

            if not chat_id:
                logger.warning(f"No chat_id: {json.dumps(data, ensure_ascii=False)[:200]}")
                return

            text = self.extract_text(data.get("message_segment", {}))
            if not text:
                return

            rid = None
            try:
                rid = int(data.get("message_info", {}).get("message_id", 0))
            except (ValueError, TypeError):
                pass

            await self.send_message(chat_id, text, reply_to=rid)
        except Exception:
            logger.exception("forward_response failed")
