"""src/recv_handler.py — Telegram 消息接收与转换."""

from __future__ import annotations

import json
import logging
import time
from typing import Optional

from maim_message import (
    APIMessageBase,
    MessageDim,
    Seg,
    BaseMessageInfo,
    SenderInfo,
    UserInfo,
    GroupInfo,
    FormatInfo,
)

logger = logging.getLogger("tg-adapter")


def tg_update_to_maim(update: dict, platform: str) -> Optional[APIMessageBase]:
    """Telegram Update → APIMessageBase."""
    msg = update.get("message") or update.get("channel_post")
    if not msg:
        return None

    chat = msg.get("chat", {})
    from_user = msg.get("from", {})
    message_id = str(msg.get("message_id", ""))
    timestamp = msg.get("date", time.time())
    text = msg.get("text") or msg.get("caption") or ""

    segments = []

    photos = msg.get("photo")
    if photos:
        segments.append(Seg(type="image", data=photos[-1].get("file_id", "")))

    sticker = msg.get("sticker")
    if sticker:
        if not text:
            text = f"[Sticker: {sticker.get('emoji', '')}]"
        segments.append(Seg(type="image", data=sticker.get("file_id", "")))

    if text:
        segments.append(Seg(type="text", data=str(text)))
    if not segments:
        segments.append(Seg(type="text", data="[unsupported message]"))

    message_segment = (
        segments[0] if len(segments) == 1 else Seg(type="seglist", data=segments)
    )

    sender_user = UserInfo(
        platform=platform,
        user_id=str(from_user.get("id", "")),
        user_nickname=(
            from_user.get("first_name", "")
            + (f" {from_user.get('last_name', '')}" if from_user.get("last_name") else "")
        ),
        user_cardname=from_user.get("username"),
    )

    chat_type = chat.get("type", "private")
    if chat_type in ("group", "supergroup"):
        gi = GroupInfo(
            platform=platform,
            group_id=str(chat.get("id", "")),
            group_name=chat.get("title", ""),
        )
        sender_info = SenderInfo(user_info=sender_user, group_info=gi)
    else:
        sender_info = SenderInfo(user_info=sender_user)

    return APIMessageBase(
        message_info=BaseMessageInfo(
            platform=platform,
            message_id=message_id,
            time=float(timestamp),
            format_info=FormatInfo(
                content_format=["text", "image"],
                accept_format=["text", "image", "reply"],
            ),
            sender_info=sender_info,
        ),
        message_segment=message_segment,
        message_dim=MessageDim(api_key="", platform=platform),
    )
