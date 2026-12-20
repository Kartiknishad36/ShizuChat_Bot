from pyrogram.types import InlineKeyboardButton

from config import SUPPORT_GRP, UPDATE_CHNL
from shizuchat import OWNER, shizuchat

_U = lambda: getattr(shizuchat, "username", None) or "ShizuChatBot"

START_BOT = [
    [
        InlineKeyboardButton(
            text="❮ ᴀᴅᴅ ᴍᴇ ɪɴ ɢʀᴏᴜᴘ ❯",
            url=f"https://t.me/{_U()}?startgroup=true",
        ),
    ],
    [
        InlineKeyboardButton(text="ᴏᴡɴᴇʀ", user_id=OWNER),
        InlineKeyboardButton(text="sᴜᴘᴘᴏʀᴛ", url=f"https://t.me/{SUPPORT_GRP}"),
    ],
    [
        InlineKeyboardButton(text="❮ ʜᴇʟᴘ & ᴄᴍᴅs ❯", callback_data="HELP"),
    ],
]


DEV_OP = [
    [
        InlineKeyboardButton(
            text="❮ ᴀᴅᴅ ᴍᴇ ɪɴ ɢʀᴏᴜᴘ ❯",
            url=f"https://t.me/{_U()}?startgroup=true",
        ),
    ],
    [
        InlineKeyboardButton(text="ᴏᴡɴᴇʀ", user_id=OWNER),
        InlineKeyboardButton(text="sᴜᴘᴘᴏʀᴛ", url=f"https://t.me/{SUPPORT_GRP}"),
    ],
    [
        InlineKeyboardButton(text="❮ ʜᴇʟᴘ & ᴄᴍᴅs ❯", callback_data="HELP"),
        InlineKeyboardButton(text="sᴏᴜʀᴄᴇ", callback_data="SOURCE"),
    ],
]

PNG_BTN = [
    [
        InlineKeyboardButton(
            text="❮ ᴀᴅᴅ ᴍᴇ ɪɴ ɢʀᴏᴜᴘ ❯",
            url=f"https://t.me/{_U()}?startgroup=true",
        ),
    ],
    [
        InlineKeyboardButton(
            text="sᴜᴘᴘᴏʀᴛ",
            url=f"https://t.me/{SUPPORT_GRP}",
        ),
    ],
]

HELP_BTN = [
    [
        InlineKeyboardButton(text="ᴄʜᴀᴛʙᴏᴛ", callback_data="CHATBOT_CMD"),
        InlineKeyboardButton(text="ᴛᴏᴏʟs", callback_data="TOOLS_DATA"),
    ],
    [
        InlineKeyboardButton(text="ᴀɪ ʙᴏᴛ", callback_data="AI_BOT"),
        InlineKeyboardButton(text="ᴀᴅᴍɪɴ", callback_data="ADMINS_CMD"),
    ],
    [InlineKeyboardButton(text="« ʙᴀᴄᴋ »", callback_data="BACK")],
]

CLOSE_BTN = [[InlineKeyboardButton(text="« ᴄʟᴏsᴇ »", callback_data="CLOSE")]]

BACK = [[InlineKeyboardButton(text="« ʙᴀᴄᴋ »", callback_data="BACK")]]

CHATBOT_BACK = [[InlineKeyboardButton(text="« ʙᴀᴄᴋ »", callback_data="CHATBOT_BACK")]]

HELP_START = [[InlineKeyboardButton(text="« ʜᴇʟᴘ »", callback_data="HELP")]]

ABOUT_BTN = [
    [InlineKeyboardButton(text="sᴜᴘᴘᴏʀᴛ", url=f"https://t.me/{SUPPORT_GRP}")],
    [InlineKeyboardButton(text="« ʙᴀᴄᴋ »", callback_data="BACK")],
]
