import random
from datetime import datetime, timedelta

from deep_translator import GoogleTranslator
from pyrogram import Client, filters
from pyrogram.errors import MessageEmpty
from pyrogram.types import Message

from config import MONGO_URL
from shizuchat import LOGGER, db, mongo, shizuchat
from shizuchat.database.chats import add_served_chat
from shizuchat.database.users import add_served_user
from shizuchat.plugin.helpers import CHATBOT_ON, chatai, languages

translator = GoogleTranslator()

# Safe when MONGO fails / db is None
if db is not None:
    lang_db = db.ChatLangDb.LangCollection
    status_db = db.chatbot_status_db.status
else:
    lang_db = None
    status_db = None

replies_cache = []
blocklist = {}
message_counts = {}


async def load_replies_cache():
    global replies_cache
    try:
        replies_cache = await chatai.find().to_list(length=None)
        LOGGER.info(f"Chatbot cache loaded: {len(replies_cache or [])} replies")
    except Exception as e:
        LOGGER.error(f"load_replies_cache: {e}")
        replies_cache = []


async def save_reply(original_message: Message, reply_message: Message):
    global replies_cache
    try:
        reply_data = {
            "word": original_message.text,
            "text": None,
            "check": "none",
        }

        if reply_message.sticker:
            reply_data["text"] = reply_message.sticker.file_id
            reply_data["check"] = "sticker"
        elif reply_message.photo:
            reply_data["text"] = reply_message.photo.file_id
            reply_data["check"] = "photo"
        elif reply_message.video:
            reply_data["text"] = reply_message.video.file_id
            reply_data["check"] = "video"
        elif reply_message.audio:
            reply_data["text"] = reply_message.audio.file_id
            reply_data["check"] = "audio"
        elif reply_message.animation:
            reply_data["text"] = reply_message.animation.file_id
            reply_data["check"] = "gif"
        elif reply_message.voice:
            reply_data["text"] = reply_message.voice.file_id
            reply_data["check"] = "voice"
        elif reply_message.text:
            reply_data["text"] = reply_message.text
            reply_data["check"] = "none"
        else:
            return

        if reply_data["text"]:
            await chatai.insert_one(reply_data)
            replies_cache.append(reply_data)
    except Exception as e:
        LOGGER.error(f"save_reply: {e}")


async def get_reply(word: str):
    if not word:
        return random.choice(replies_cache) if replies_cache else None
    relevant_replies = [reply for reply in replies_cache if reply.get("word") == word]
    if not relevant_replies:
        relevant_replies = replies_cache
    return random.choice(relevant_replies) if relevant_replies else None


async def get_chat_language(chat_id):
    if lang_db is None:
        return None
    try:
        chat_lang = await lang_db.find_one({"chat_id": chat_id})
        return chat_lang["language"] if chat_lang and "language" in chat_lang else None
    except Exception:
        return None


@shizuchat.on_message(filters.incoming & ~filters.bot & ~filters.via_bot & ~filters.service)
async def chatbot_response(client: Client, message: Message):
    global blocklist, message_counts
    try:
        if not message.from_user:
            return

        user_id = message.from_user.id
        chat_id = message.chat.id
        current_time = datetime.now()

        blocklist = {uid: time for uid, time in blocklist.items() if time > current_time}

        if user_id in blocklist:
            return

        if user_id not in message_counts:
            message_counts[user_id] = {"count": 1, "last_time": current_time}
        else:
            time_diff = (current_time - message_counts[user_id]["last_time"]).total_seconds()
            if time_diff <= 3:
                message_counts[user_id]["count"] += 1
            else:
                message_counts[user_id] = {"count": 1, "last_time": current_time}

            if message_counts[user_id]["count"] >= 6:
                blocklist[user_id] = current_time + timedelta(minutes=1)
                message_counts.pop(user_id, None)
                await message.reply_text(
                    f"**ʜᴇʏ, {message.from_user.mention}**\n\n"
                    "ʏᴏᴜ ᴀʀᴇ ʙʟᴏᴄᴋᴇᴅ ꜰᴏʀ 1 ᴍɪɴᴜᴛᴇ ᴅᴜᴇ ᴛᴏ ꜱᴘᴀᴍ.\n"
                    "ᴛʀʏ ᴀɢᴀɪɴ ᴀꜰᴛᴇʀ 1 ᴍɪɴᴜᴛᴇ 😁."
                )
                return

        if status_db is not None:
            try:
                chat_status = await status_db.find_one({"chat_id": chat_id})
                if chat_status and chat_status.get("status") == "disabled":
                    return
            except Exception:
                pass

        text = message.text or message.caption or ""

        # ignore commands — handled by other modules
        if text and any(text.startswith(prefix) for prefix in ["!", "/", ".", "?", "@", "#"]):
            try:
                if message.chat.type.name in ("GROUP", "SUPERGROUP"):
                    await add_served_chat(chat_id)
                else:
                    await add_served_user(user_id)
            except Exception:
                pass
            return

        # reply when: reply to bot OR normal message (not a reply to someone else)
        should_reply = False
        if message.reply_to_message and message.reply_to_message.from_user:
            if message.reply_to_message.from_user.id == shizuchat.id:
                should_reply = True
        else:
            should_reply = True

        if should_reply and text:
            reply_data = await get_reply(text)

            if reply_data:
                response_text = reply_data.get("text")
                chat_lang = await get_chat_language(chat_id)
                check = reply_data.get("check") or "none"

                if check == "sticker":
                    await message.reply_sticker(response_text)
                elif check == "photo":
                    await message.reply_photo(response_text)
                elif check == "video":
                    await message.reply_video(response_text)
                elif check == "audio":
                    await message.reply_audio(response_text)
                elif check == "gif":
                    await message.reply_animation(response_text)
                elif check == "voice":
                    await message.reply_voice(response_text)
                else:
                    translated_text = response_text
                    if chat_lang and chat_lang != "nolang" and response_text:
                        try:
                            translated_text = GoogleTranslator(
                                source="auto", target=chat_lang
                            ).translate(response_text) or response_text
                        except Exception:
                            translated_text = response_text
                    await message.reply_text(translated_text or "Hmm?")
            else:
                # empty DB — still reply so user knows bot is alive
                await message.reply_text(
                    random.choice(
                        [
                            "Haan bolo? 😊",
                            "Main sun raha hu...",
                            "Kya haal hai?",
                            "Hmm, samajh gaya. Aur batao?",
                            "Bolo na 💬",
                        ]
                    )
                )

        # learn from replies
        if message.reply_to_message and message.reply_to_message.from_user:
            try:
                await save_reply(message.reply_to_message, message)
            except Exception:
                pass

    except MessageEmpty:
        try:
            await message.reply_text("🙄🙄")
        except Exception:
            pass
    except Exception as e:
        LOGGER.error(f"chatbot_response: {type(e).__name__}: {e}")
