
import asyncio
import json
import logging
import os
import re
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from dotenv import load_dotenv
from telethon import TelegramClient
from telethon.sessions import StringSession
from telethon.tl.types import Message

load_dotenv(Path(__file__).with_name(".env"))

SOURCE_CHANNEL = os.getenv(
    "SOURCE_CHANNEL", "@HABESHALISTS"
)
TARGET_CHANNEL = os.getenv(
    "TARGET_CHANNEL", "@ETHIODIASPORATECH"
)

DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
DATA_DIR.mkdir(parents=True, exist_ok=True)

STATE_FILE = DATA_DIR / "posted_ids.json"

LOCAL_TZ = ZoneInfo("Africa/Addis_Ababa")
CHINESE_REGEX = re.compile(r"[\u4e00-\u9fff]")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s"
)

logger = logging.getLogger(__name__)


def load_posted_ids():
    if STATE_FILE.exists():
        try:
            with STATE_FILE.open("r", encoding="utf-8") as file:
                values = json.load(file)
            if not isinstance(values, list):
                raise ValueError("state file must contain a JSON array")
            return {int(value) for value in values}
        except (json.JSONDecodeError, OSError, TypeError, ValueError) as error:
            logger.exception("Failed to load state file %s", STATE_FILE)
            raise RuntimeError("Invalid Telegram forwarding state") from error
    return set()


def save_posted_ids(posted_ids):
    temp_file = STATE_FILE.with_suffix(".tmp")

    with temp_file.open("w", encoding="utf-8") as file:
        json.dump(sorted(posted_ids), file)

    temp_file.replace(STATE_FILE)


async def main():
    missing = [
        name
        for name in ("API_ID", "API_HASH", "SESSION_STRING")
        if not os.getenv(name)
    ]
    if missing:
        raise RuntimeError(
            "Missing required environment variables: " + ", ".join(missing)
        )

    try:
        api_id = int(os.environ["API_ID"])
    except ValueError as error:
        raise RuntimeError("API_ID must be an integer") from error

    api_hash = os.environ["API_HASH"]
    session_string = os.environ["SESSION_STRING"]

    today = datetime.now(LOCAL_TZ).date()
    posted_ids = load_posted_ids()
    new_count = 0

    logger.info("Starting Telegram forwarding for %s", today)

    async with TelegramClient(
        StringSession(session_string),
        api_id,
        api_hash
    ) as client:

        todays_messages = []

        async for message in client.iter_messages(SOURCE_CHANNEL):

            if not isinstance(message, Message):
                continue

            msg_date = message.date.astimezone(LOCAL_TZ).date()

            if msg_date < today:
                break

            if msg_date != today:
                continue

            if message.id in posted_ids:
                continue

            text = message.raw_text or ""

            if CHINESE_REGEX.search(text):
                logger.info(
                    "Skipping Chinese message: %s",
                    message.id
                )
                continue

            todays_messages.append(message)

        todays_messages.reverse()

        for msg in todays_messages:

            try:
                # Forward original message, including supported media.
                await client.forward_messages(
                    TARGET_CHANNEL,
                    msg
                )

                posted_ids.add(msg.id)
                save_posted_ids(posted_ids)

                new_count += 1

                logger.info(
                    "Successfully forwarded message ID %s",
                    msg.id
                )

                await asyncio.sleep(1)

            except Exception:
                logger.exception(
                    "Failed to forward message ID %s",
                    msg.id
                )
                raise

    logger.info(
        "Completed. Forwarded %s new messages for %s",
        new_count,
        today
    )


if __name__ == "__main__":
    asyncio.run(main())
