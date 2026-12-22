import os
import asyncio
import importlib
import threading

from flask import Flask
from pyrogram import idle
from pyrogram.types import BotCommand

import config
from config import OWNER_ID
from shizuchat import LOGGER, load_clone_owners, shizuchat, userbot
from shizuchat.modules import ALL_MODULES


async def anony_boot():
    # 1) Load ALL modules FIRST so handlers exist before updates flow
    for all_module in ALL_MODULES:
        try:
            importlib.import_module("shizuchat.modules." + all_module)
            LOGGER.info(f"Successfully imported : {all_module}")
        except Exception as e:
            LOGGER.error(f"Failed import {all_module}: {e}")

    # 2) Chatbot reply cache
    try:
        from shizuchat.modules.chatbot import load_replies_cache

        await load_replies_cache()
    except Exception as e:
        LOGGER.error(f"chatbot cache load failed: {e}")

    # 3) Start client
    try:
        await shizuchat.start()
        try:
            await shizuchat.send_message(
                int(OWNER_ID),
                f"**{shizuchat.mention} ɪꜱ ꜱᴛᴀʀᴛᴇᴅ❤️**\nModules: `{len(ALL_MODULES)}`",
            )
        except Exception:
            LOGGER.info(f"@{shizuchat.username} Started — open bot from owner id.")

        try:
            from shizuchat.modules.Clone import restart_bots
            from shizuchat.modules.Id_chatbot import restart_idchatbots

            asyncio.create_task(restart_bots())
            asyncio.create_task(restart_idchatbots())
        except Exception as e:
            LOGGER.error(f"clone restart: {e}")

        try:
            await load_clone_owners()
        except Exception as e:
            LOGGER.error(f"clone owners: {e}")

        if config.STRING1:
            try:
                await userbot.start()
                try:
                    await shizuchat.send_message(int(OWNER_ID), "ɪᴅ-ᴄʜᴀᴛʙᴏᴛ ᴀʟꜱᴏ ꜱᴛᴀʀᴛᴇᴅ 💕")
                except Exception:
                    pass
            except Exception as ex:
                LOGGER.error(f"Error starting id-chatbot: {ex}")
    except Exception as ex:
        LOGGER.error(f"boot start error: {ex}")

    try:
        await shizuchat.set_bot_commands(
            commands=[
                BotCommand("start", "start the bot"),
                BotCommand("help", "help menu"),
                BotCommand("ping", "check bot alive"),
                BotCommand("chatbot", "enable/disable chatbot"),
                BotCommand("id", "get user/chat id"),
            ]
        )
        LOGGER.info("Bot commands set successfully.")
    except Exception as ex:
        LOGGER.error(f"Failed to set bot commands: {ex}")

    LOGGER.info(f"@{getattr(shizuchat, 'username', 'bot')} Started.")
    LOGGER.info(f"Loaded modules: {', '.join(ALL_MODULES)}")
    await idle()


web = Flask(__name__)


@web.route("/")
def home():
    return "ShizuChat Bot is running OK"


@web.route("/health")
def health():
    return "ok", 200


def run_flask():
    port = int(os.getenv("PORT", "8000"))
    web.run(host="0.0.0.0", port=port, threaded=True, use_reloader=False)


if __name__ == "__main__":
    t = threading.Thread(target=run_flask, daemon=True)
    t.start()
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(anony_boot())
    except KeyboardInterrupt:
        pass
    LOGGER.info("Stopping ShizuChat Bot...")
