import os
import sys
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
from shizuchat.modules.Clone import restart_bots
from shizuchat.modules.Id_chatbot import restart_idchatbots


async def anony_boot():
    try:
        await shizuchat.start()
        try:
            await shizuchat.send_message(
                int(OWNER_ID),
                f"**{shizuchat.mention} ɪꜱ ꜱᴛᴀʀᴛᴇᴅ❤️**",
            )
        except Exception:
            LOGGER.info(f"@{shizuchat.username} Started — open bot from owner id.")

        asyncio.create_task(restart_bots())
        asyncio.create_task(restart_idchatbots())
        await load_clone_owners()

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
        LOGGER.error(ex)

    for all_module in ALL_MODULES:
        try:
            importlib.import_module("shizuchat.modules." + all_module)
            LOGGER.info(f"Successfully imported : {all_module}")
        except Exception as e:
            LOGGER.error(f"Failed import {all_module}: {e}")

    # chatbot reply cache (after chatbot module import)
    try:
        from shizuchat.modules.chatbot import load_replies_cache

        await load_replies_cache()
    except Exception as e:
        LOGGER.error(f"chatbot cache load failed: {e}")

    try:
        await shizuchat.set_bot_commands(
            commands=[
                BotCommand("start", "✧ start the bot ✧"),
                BotCommand("help", "✧ get the help menu ✧"),
                BotCommand("ping", "✧ check if bot is alive ✧"),
                BotCommand("chatbot", "✧ enable/disable chatbot ✧"),
                BotCommand("shipping", "✧ couples of day ✧"),
                BotCommand("rankings", "✧ user msg leaderboard ✧"),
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
    return "ShizuChat Bot is running ✅"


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
