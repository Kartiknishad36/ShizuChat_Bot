import time
import logging
from pyrogram import filters

import config

try:
    from shizuchat.database.mongo import pymongodb
except Exception:
    pymongodb = None

LOGGER = logging.getLogger(__name__)

SUDOERS = filters.user()
HAPP = None
_boot_ = time.time()

XCB = ["/", "@", ".", "com", ":", "git", "heroku", "push", "https", "HEAD", "main"]

db = {}
clonedb = {}


def dbb():
    global db, clonedb
    db = {}
    clonedb = {}
    LOGGER.info("Database Initialized.")


def sudo():
    global SUDOERS
    OWNER = config.OWNER_ID
    owners = OWNER if isinstance(OWNER, (list, tuple, set)) else [OWNER]
    if not config.MONGO_URL or pymongodb is None:
        for user_id in owners:
            if user_id:
                SUDOERS.add(int(user_id))
    else:
        try:
            sudoersdb = pymongodb.sudoers
            row = sudoersdb.find_one({"sudo": "sudo"})
            sudoers = [] if not row else list(row.get("sudoers") or [])
            for user_id in owners:
                if not user_id:
                    continue
                SUDOERS.add(int(user_id))
                if user_id not in sudoers:
                    sudoers.append(user_id)
            sudoersdb.update_one(
                {"sudo": "sudo"},
                {"$set": {"sudoers": sudoers}},
                upsert=True,
            )
            for x in sudoers:
                SUDOERS.add(int(x))
        except Exception as e:
            LOGGER.error(f"sudo load: {e}")
            for user_id in owners:
                if user_id:
                    SUDOERS.add(int(user_id))
    LOGGER.info("Sudoers Loaded.")


try:
    import heroku3  # noqa: F401
except Exception:
    heroku3 = None
