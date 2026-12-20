from motor.motor_asyncio import AsyncIOMotorClient as _mongo_client_
from pymongo import MongoClient
import logging

import config

LOGGER = logging.getLogger(__name__)

if not config.MONGO_URL:
    LOGGER.error("MONGO_URL missing — database features disabled")
    mongodb = None
    pymongodb = None
else:
    try:
        _mongo_async_ = _mongo_client_(config.MONGO_URL)
        _mongo_sync_ = MongoClient(config.MONGO_URL)
        mongodb = _mongo_async_.BADMUSIC
        pymongodb = _mongo_sync_.BADMUSIC
        LOGGER.info("database.mongo connected")
    except Exception as e:
        LOGGER.error(f"database.mongo failed: {e}")
        mongodb = None
        pymongodb = None
