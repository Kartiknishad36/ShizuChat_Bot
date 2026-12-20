from shizuchat import shizuchat
from pyrogram import filters
from pyrogram.enums import ChatAction
from pyrogram.types import Message
from config import *
from config import OWNER_USERNAME
from shizuchat.modules.helpers.inline import DEV_OP
try:
    from BadAPI import api
except Exception:
    class _FakeAPI:
        async def bard(self, *a, **k):
            return "BadAPI not installed"
        async def gemini(self, *a, **k):
            return "BadAPI not installed"
        async def chatgpt(self, *a, **k):
            return "BadAPI not installed"
        def __getattr__(self, name):
            async def _(*a, **k):
                return "BadAPI not installed"
            return _
    api = _FakeAPI()

@shizuchat.on_message(filters.command(["chatgpt", "ai", "ask"], prefixes=["+", ".", "/", "?", "$", "#", "!"]))
async def chatgpt_hnda(client, message: Message):
    if len(message.command) < 2 and not message.reply_to_message:
        await message.reply_text("Example:\n\n`/chatgpt where is tajmahal?`")
        return
    if message.reply_to_message and message.reply_to_message.text:
        user_text = message.reply_to_message.text
    else:
        user_text = " ".join(message.command[1:])
    await client.send_chat_action(message.chat.id, ChatAction.TYPING)
    try:
        results = await api.chatgpt(user_text)
        await message.reply_text(results)
    except Exception as e:
        await message.reply_text(f"error: {e}")
