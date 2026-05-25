"""src/qq_emoji_list.py — QQ 表情与 TG Emoji 映射表（预留扩展）."""

from __future__ import annotations

# QQ 表情 ID → TG Emoji / 描述
QQ_EMOJI_MAP: dict[int, str] = {
    # 常用表情
    0: "😀",
    1: "😭",
    2: "😍",
    3: "😘",
    4: "😜",
    5: "😳",
    6: "😡",
    7: "😨",
    8: "😓",
    9: "😴",
    10: "😏",
    11: "🤣",
    12: "😎",
    13: "👏",
    14: "👍",
    15: "🙏",
    # 更多可通过 QQ 表情 ID 扩展
}


def qq_emoji_to_tg(emoji_id: int) -> str:
    """将 QQ 表情 ID 转换为 TG 可显示的 emoji."""
    return QQ_EMOJI_MAP.get(emoji_id, f"[QQ表情:{emoji_id}]")


def is_qq_emoji(text: str) -> bool:
    """简易检测文本是否为 QQ 表情代码."""
    return text.startswith("[CQ:face,id=")
