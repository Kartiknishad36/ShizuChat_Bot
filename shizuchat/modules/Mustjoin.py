from pyrogram import Client, filters
from pyrogram.types import InlineKeyboardMarkup, InlineKeyboardButton, Message
from pyrogram.errors import ChatAdminRequired, UserNotParticipant, ChatWriteForbidden

from shizuchat import shizuchat as app
from config import UPDATE_CHNL

# Force-subscribe channel: https://t.me/Murda_1
MUST_JOIN = (UPDATE_CHNL or "Murda_1").replace("https://t.me/", "").replace("http://t.me/", "").strip("@/ ") or "Murda_1"
MUST_JOIN_LINK = f"https://t.me/{MUST_JOIN}"


@app.on_message(filters.incoming & filters.private, group=-1)
async def must_join_channel(app: Client, msg: Message):
    if not MUST_JOIN:
        return
    if not msg.from_user:
        return
    try:
        try:
            await app.get_chat_member(MUST_JOIN, msg.from_user.id)
        except UserNotParticipant:
            link = MUST_JOIN_LINK
            try:
                await msg.reply_photo(
                    photo="https://envs.sh/Tn_.jpg",
                    caption=(
                        f"**👋 ʜᴇʟʟᴏ {msg.from_user.mention},**\n\n"
                        f"**ʏᴏᴜ ɴᴇᴇᴅ ᴛᴏ ᴊᴏɪɴ ᴛʜᴇ [ᴄʜᴀɴɴᴇʟ]({link}) "
                        f"ᴛᴏ sᴇɴᴅ ᴍᴇssᴀɢᴇs ɪɴ ᴛʜɪs ʙᴏᴛ.**"
                    ),
                    reply_markup=InlineKeyboardMarkup(
                        [[InlineKeyboardButton("๏ ᴊᴏɪɴ ᴄʜᴀɴɴᴇʟ ๏", url=link)]]
                    ),
                )
                await msg.stop_propagation()
            except ChatWriteForbidden:
                pass
    except ChatAdminRequired:
        print(f"Promote me as admin in must-join chat: {MUST_JOIN} ({MUST_JOIN_LINK})")
