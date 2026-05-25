"""src/adapter.py — 核心适配器，整合所有模块."""

from __future__ import annotations

import asyncio
import json
import logging
from typing import Optional

import aiohttp

from . import mmc_com_layer
from . import recv_handler
from . import send_handler
from . import config as cfg_mod
from . import utils

logger = logging.getLogger("tg-adapter")


class TGMaiBotAdapter:
    def __init__(self, cfg: dict):
        self.cfg = cfg
        self.session: Optional[aiohttp.ClientSession] = None
        self.send: Optional[send_handler.SendHandler] = None
        self.mmc: Optional[mmc_com_layer.MMCComLayer] = None
        self.acl: Optional[utils.AccessControl] = None
        self.pool: Optional["__import__('src.response_pool', fromlist=['ResponsePool']).ResponsePool"] = None  # noqa
        self._running = False
        self._config_mtime: float = 0.0

    async def start(self) -> None:
        self._running = True
        self.session = aiohttp.ClientSession()
        self.send = send_handler.SendHandler(
            self.cfg["telegram"]["bot_token"], self.session
        )

        me = await self.send.get_me()
        uname = me.get("result", {}).get("username", "?")
        logger.info(f"TG bot online: @{uname}")

        self.acl = utils.AccessControl(self.cfg)
        self._config_mtime = cfg_mod.get_config_mtime()

        self.mmc = mmc_com_layer.MMCComLayer(self.cfg)
        self.mmc.on_message(self._on_maim_msg)
        await self.mmc.connect()

        # Optional response pool
        from .response_pool import ResponsePool
        self.pool = ResponsePool()
        await self.pool.start()

        await self._poll()

    async def stop(self) -> None:
        self._running = False
        if self.pool:
            await self.pool.stop()
        if self.mmc:
            await self.mmc.disconnect()
        if self.session:
            await self.session.close()
        logger.info("Adapter stopped")

    async def _reload_config(self) -> None:
        mtime = cfg_mod.get_config_mtime()
        if mtime > self._config_mtime:
            self.cfg = cfg_mod.load_config()
            self.acl.reload(self.cfg)
            self._config_mtime = mtime
            logger.info("Config hot-reloaded")

    async def _on_maim_msg(self, data: dict) -> None:
        """MaiBot → 排队发送到 TG."""
        logger.debug(f"MaiBot -> TG: {json.dumps(data, ensure_ascii=False)[:200]}")
        if self.pool:
            self.pool.enqueue(self.send.forward_response, data)

    async def _poll(self) -> None:
        platform = self.cfg["maim_message"]["platform"]
        offset = 0

        while self._running:
            try:
                await self._reload_config()

                url = (
                    f"https://api.telegram.org/bot"
                    f"{self.cfg['telegram']['bot_token']}/getUpdates"
                )
                params = {
                    "offset": offset,
                    "timeout": 30,
                    "allowed_updates": ["message", "channel_post"],
                }

                async with self.session.post(
                    url, json=params, timeout=aiohttp.ClientTimeout(total=35)
                ) as resp:
                    result = await resp.json()

                if not result.get("ok"):
                    logger.error(f"getUpdates error: {result}")
                    await asyncio.sleep(5)
                    continue

                for upd in result.get("result", []):
                    offset = upd["update_id"] + 1

                    msg = upd.get("message") or upd.get("channel_post")
                    if not msg:
                        continue

                    chat = msg.get("chat", {})
                    frm = msg.get("from", {})
                    uid = str(frm.get("id", ""))
                    ctype = chat.get("type", "private")
                    gid = (
                        str(chat.get("id", ""))
                        if ctype in ("group", "supergroup")
                        else ""
                    )

                    if not self.acl.check(user_id=uid, group_id=gid):
                        logger.info(f"Filtered: uid={uid} gid={gid}")
                        continue

                    apim = recv_handler.tg_update_to_maim(upd, platform)
                    if apim is None:
                        continue

                    logger.debug(
                        f"TG -> MaiBot: {json.dumps(apim.to_dict(), ensure_ascii=False)[:200]}"
                    )
                    await self.mmc.send(apim)

            except asyncio.CancelledError:
                break
            except Exception:
                logger.exception("poll error")
                await asyncio.sleep(5)
