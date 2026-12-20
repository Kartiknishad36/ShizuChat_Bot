import logging
import os
import asyncio
from pyrogram.enums import ParseMode
from pyrogram import Client, filters
from pyrogram.errors.exceptions.bad_request_400 import AccessTokenExpired, AccessTokenInvalid
import config
from pyrogram.types import BotCommand
from config import API_HASH, API_ID, OWNER_ID
from shizuchat import CLONE_OWNERS
from shizuchat import shizuchat as app
from shizuchat import db as mongodb

CLONES = set()
if mongodb is not None:
    cloneownerdb = mongodb.cloneownerdb
    clonebotdb = mongodb.clonebotdb
else:
    cloneownerdb = None
    clonebotdb = None

async def save_clonebot_owner(bot_id, user_id):
    if cloneownerdb is None:
        return
    await cloneownerdb.insert_one({"bot_id": bot_id, "user_id": user_id})

@app.on_message(filters.command(["clone", "host", "deploy"]))
async def clone_txt(client, message):
    if clonebotdb is None:
        await message.reply_text("MongoDB not configured.")
        return
    if len(message.command) > 1:
        bot_token = message.text.split("/clone", 1)[1].strip()
        mi = await message.reply_text("Please wait while I check the bot token.")
        try:
            ai = Client(bot_token, API_ID, API_HASH, bot_token=bot_token, plugins=dict(root="shizuchat/plugin"))
            await ai.start()
            bot = await ai.get_me()
            bot_id = bot.id
            user_id = message.from_user.id
            CLONE_OWNERS[bot_id] = user_id
            await ai.set_bot_commands([
                BotCommand("start", "start the bot"),
                BotCommand("help", "get the help menu"),
                BotCommand("ping", "check if the bot is alive"),
            ])
        except (AccessTokenExpired, AccessTokenInvalid):
            await mi.edit_text("Invalid bot token.")
            return
        except Exception as e:
            cloned_bot = await clonebotdb.find_one({"token": bot_token})
            if cloned_bot:
                await mi.edit_text("Your bot is already cloned.")
                return

        await mi.edit_text("Cloning process started...")
        try:
            details = {
                "bot_id": bot.id,
                "is_bot": True,
                "user_id": user_id,
                "name": bot.first_name,
                "token": bot_token,
                "username": bot.username,
            }
            await app.send_message(int(OWNER_ID), f"New clone: @{bot.username}\n{details}")
            await clonebotdb.insert_one(details)
            CLONES.add(bot.id)
            await mi.edit_text(f"Bot @{bot.username} cloned successfully.")
        except BaseException as e:
            logging.exception("Error while cloning bot.")
            await mi.edit_text(f"Error: <code>{e}</code>")
    else:
        await message.reply_text("Provide bot token after /clone from @BotFather.")

@app.on_message(filters.command("cloned"))
async def list_cloned_bots(client, message):
    if clonebotdb is None:
        await message.reply_text("MongoDB not configured.")
        return
    try:
        cloned_bots_list = await clonebotdb.find().to_list(length=None)
        if not cloned_bots_list:
            await message.reply_text("No bots have been cloned yet.")
            return
        text = f"**Total Cloned Bots:** {len(cloned_bots_list)}\n\n"
        for bot in cloned_bots_list:
            text += f"**Bot ID:** `{bot['bot_id']}`\n**Bot Name:** {bot['name']}\n**Username:** @{bot['username']}\n\n"
        await message.reply_text(text)
    except Exception as e:
        logging.exception(e)
        await message.reply_text("Error listing cloned bots.")

@app.on_message(filters.command(["deletecloned", "delcloned", "delclone", "deleteclone", "removeclone", "cancelclone"]))
async def delete_cloned_bot(client, message):
    if clonebotdb is None:
        await message.reply_text("MongoDB not configured.")
        return
    try:
        if len(message.command) < 2:
            await message.reply_text("Provide the bot token after the command.")
            return
        bot_token = " ".join(message.command[1:])
        ok = await message.reply_text("Checking token...")
        cloned_bot = await clonebotdb.find_one({"token": bot_token})
        if cloned_bot:
            await clonebotdb.delete_one({"token": bot_token})
            CLONES.discard(cloned_bot["bot_id"])
            await ok.edit_text("Cloned bot removed from database.")
        else:
            await message.reply_text("Token not in cloned list.")
    except Exception as e:
        await message.reply_text(f"Error: {e}")
        logging.exception(e)

async def restart_bots():
    if clonebotdb is None:
        return
    global CLONES
    try:
        logging.info("Restarting all cloned bots...")
        bots = [bot async for bot in clonebotdb.find()]

        async def restart_bot(bot):
            bot_token = bot["token"]
            ai = Client(bot_token, API_ID, API_HASH, bot_token=bot_token, plugins=dict(root="shizuchat/plugin"))
            try:
                await ai.start()
                bot_info = await ai.get_me()
                if bot_info.id not in CLONES:
                    CLONES.add(bot_info.id)
            except (AccessTokenExpired, AccessTokenInvalid):
                await clonebotdb.delete_one({"token": bot_token})
            except Exception as e:
                logging.exception(f"Restart error: {e}")

        await asyncio.gather(*(restart_bot(bot) for bot in bots))
    except Exception as e:
        logging.exception("Error while restarting bots.")

@app.on_message(filters.command("delallclone") & filters.user(int(OWNER_ID)))
async def delete_all_cloned_bots(client, message):
    if clonebotdb is None:
        await message.reply_text("MongoDB not configured.")
        return
    try:
        a = await message.reply_text("Deleting all cloned bots...")
        await clonebotdb.delete_many({})
        CLONES.clear()
        await a.edit_text("All cloned bots deleted.")
    except Exception as e:
        await message.reply_text(f"Error: {e}")
        logging.exception(e)
