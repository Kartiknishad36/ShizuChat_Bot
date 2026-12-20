import asyncio
import logging
import time

from motor.motor_asyncio import AsyncIOMotorClient as MongoCli
from pymongo import MongoClient
from pyrogram import Client
from pyrogram.enums import ParseMode

import config

# --- FIX 1: Abg wapas + uvloop wala loop ---
try:
    from Abg import patch  # noqa: F401
    import uvloop
    uvloop.install()
    # Abg ke baad uvloop ka loop banana ZARURI hai, warna event loop error aayega
    asyncio.set_event_loop(uvloop.new_event_loop())
except Exception as e:
    logging.getLogger(__name__).warning(f"Abg patch skipped: {e}")
    try:
        asyncio.get_event_loop()
    except RuntimeError:
        asyncio.set_event_loop(asyncio.new_event_loop())

from shizuchat.userbot.userbot import Userbot

# Abg ke baad phir se loop check
try:
    asyncio.get_event_loop()
except RuntimeError:
    asyncio.set_event_loop(asyncio.new_event_loop())

logging.basicConfig(
    format="[%(asctime)s - %(levelname)s] - %(name)s - %(message)s",
    datefmt="%d-%b-%y %H:%M:%S",
    handlers=[logging.FileHandler("log.txt"), logging.StreamHandler()],
    level=logging.INFO,
)
logging.getLogger("pyrogram").setLevel(logging.ERROR)
LOGGER = logging.getLogger(__name__)

boot = time.time()
_boot_ = time.time()
ID_CHATBOT = None
CLONE_OWNERS = {}
OWNER = config.OWNER_ID
clonedb = {}

if not config.MONGO_URL:
    LOGGER.error("MONGO_URL is missing! Set it in Railway variables.")
    mongodb = None
    db = None
    mongo = None
    cloneownerdb = None
else:
    try:
        mongodb = MongoCli(config.MONGO_URL)
        db = mongodb.Anonymous
        mongo = MongoClient(config.MONGO_URL)
        cloneownerdb = db.clone_owners
        LOGGER.info("MongoDB connected.")
    except Exception as e:
        LOGGER.error(f"MongoDB connect failed: {e}")
        mongodb = None
        db = None
        mongo = None
        cloneownerdb = None

def dbb():
    global db, clonedb
    clonedb = {}

async def load_clone_owners():
    if cloneownerdb is None:
        LOGGER.warning("clone owners skipped (no mongo)")
        return
    try:
        async for entry in cloneownerdb.find():
            bot_id = entry.get("bot_id")
            user_id = entry.get("user_id")
            if bot_id is not None and user_id is not None:
                CLONE_OWNERS[bot_id] = user_id
    except Exception as e:
        LOGGER.error(f"load_clone_owners: {e}")

async def save_clonebot_owner(bot_id, user_id):
    if cloneownerdb is None:
        return
    await cloneownerdb.update_one(
        {"bot_id": bot_id},
        {"$set": {"user_id": user_id}},
        upsert=True,
    )

async def get_clone_owner(bot_id):
    if cloneownerdb is None:
        return None
    data = await cloneownerdb.find_one({"bot_id": bot_id})
    return data.get("user_id") if data else None

async def delete_clone_owner(bot_id):
    if cloneownerdb is None:
        return
    await cloneownerdb.delete_one({"bot_id": bot_id})
    CLONE_OWNERS.pop(bot_id, None)

async def save_idclonebot_owner(clone_id, user_id):
    if cloneownerdb is None:
        return
    await cloneownerdb.update_one(
        {"clone_id": clone_id},
        {"$set": {"user_id": user_id}},
        upsert=True,
    )

async def get_idclone_owner(clone_id):
    if cloneownerdb is None:
        return None
    data = await cloneownerdb.find_one({"clone_id": clone_id})
    return data.get("user_id") if data else None

class shizuchat(Client):
    def __init__(self):
        # --- FIX 2: Client banne se just pehle loop ---
        try:
            asyncio.get_event_loop()
        except RuntimeError:
            asyncio.set_event_loop(asyncio.new_event_loop())

        self.id = 0
        self.name = "ShizuChat"
        self.username = "ShizuChatBot"
        self.mention = "ShizuChat"
        super().__init__(
            name="shizuchat",
            api_id=config.API_ID,
            api_hash=config.API_HASH,
            bot_token=config.BOT_TOKEN,
            in_memory=True,
            parse_mode=ParseMode.HTML,
        )

    async def start(self):
        await super().start()
        self.id = self.me.id
        self.name = self.me.first_name + " " + (self.me.last_name or "")
        self.username = self.me.username or "ShizuChatBot"
        self.mention = self.me.mention

    async def stop(self):
        await super().stop()

def get_readable_time(seconds: int) -> str:
    count = 0
    ping_time = ""
    time_list = []
    time_suffix_list = ["s", "m", "h", "days"]
    while count < 4:
        count += 1
        if count < 3:
            remainder, result = divmod(seconds, 60)
        else:
            remainder, result = divmod(seconds, 24)
        if seconds == 0 and remainder == 0:
            break
        time_list.append(int(result))
        seconds = int(remainder)
    for i in range(len(time_list)):
        time_list[i] = str(time_list[i]) + time_suffix_list[i]
    if len(time_list) == 4:
        ping_time += time_list.pop() + ", "
    time_list.reverse()
    ping_time += ":".join(time_list)
    return ping_time

shizuchat = shizuchat()
userbot = Userbot()
