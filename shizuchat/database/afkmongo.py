from typing import Dict, Union
import logging
from motor.motor_asyncio import AsyncIOMotorClient as MongoCli
from config import MONGO_URL

LOGGER = logging.getLogger(__name__)

if MONGO_URL:
    try:
        mongo = MongoCli(MONGO_URL)
        db = mongo.shizuchat
        afkdb = db.afk
    except Exception as e:
        LOGGER.error(f"afkmongo: {e}")
        mongo = db = afkdb = None
else:
    LOGGER.warning("afkmongo: MONGO_URL missing")
    mongo = db = afkdb = None
