"""Core commands — pure Pyrogram (no Abg). Guarantees bot replies."""
from datetime import datetime

from pyrogram import Client, filters
from pyrogram.types import Message

from shizuchat import LOGGER, shizuchat


@shizuchat.on_message(filters.command(["start", "aistart"]) & filters.private, group=1)
async def core_start_private(client: Client, message: Message):
    try:
        await message.reply_text(
            f"**Hey {message.from_user.mention}**\n\n"
            f"Main online hoon ✅\n"
            f"Bot: {shizuchat.mention}\n\n"
            f"Commands: /help /ping /chatbot /id"
        )
    except Exception as e:
        LOGGER.error(f"core_start: {e}")


@shizuchat.on_message(filters.command(["start", "aistart"]) & filters.group, group=1)
async def core_start_group(client: Client, message: Message):
    try:
        await message.reply_text(
            f"**Hey {message.from_user.mention}**\n"
            f"Group me bhi online ✅\n"
            f"Chat auto-reply ke liye: /chatbot"
        )
    except Exception as e:
        LOGGER.error(f"core_start_g: {e}")


@shizuchat.on_message(filters.command("ping"), group=1)
async def core_ping(client: Client, message: Message):
    start = datetime.now()
    m = await message.reply_text("ᴘɪɴɢɪɴɢ...")
    ms = (datetime.now() - start).microseconds / 1000
    try:
        await m.edit_text(f"**Pong!** `{ms:.0f}` ms\nBot alive ✅")
    except Exception:
        await message.reply_text(f"**Pong!** `{ms:.0f}` ms")


@shizuchat.on_message(filters.command("help"), group=1)
async def core_help(client: Client, message: Message):
    await message.reply_text(
        "**ShizuChat Help**\n\n"
        "/start — start bot\n"
        "/ping — check alive\n"
        "/help — this menu\n"
        "/chatbot — enable/disable chat reply\n"
        "/id — user/chat id\n"
        "/lang — set language\n\n"
        "Normal message bhejo → auto reply (chatbot ON hona chahiye)"
    )


@shizuchat.on_message(filters.command("id"), group=1)
async def core_id(client: Client, message: Message):
    if message.reply_to_message and message.reply_to_message.from_user:
        u = message.reply_to_message.from_user
        await message.reply_text(
            f"**User:** {u.mention}\n**ID:** `{u.id}`\n**Chat:** `{message.chat.id}`"
        )
    else:
        u = message.from_user
        await message.reply_text(
            f"**You:** {u.mention}\n**Your ID:** `{u.id}`\n**Chat ID:** `{message.chat.id}`"
        )


@shizuchat.on_message(filters.command(["alive", "bot"]), group=1)
async def core_alive(client: Client, message: Message):
    await message.reply_text(f"**Alive** ✅\n{shizuchat.mention}")
