import asyncio
import logging
from zoneinfo import ZoneInfo

from apscheduler.schedulers.blocking import BlockingScheduler

from main import main

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

LOCAL_TZ = ZoneInfo("Africa/Addis_Ababa")
scheduler = BlockingScheduler(timezone=LOCAL_TZ)


def run_daily_job():
    try:
        asyncio.run(main())
    except Exception:
        logging.exception("Daily Telegram forwarding job failed")


scheduler.add_job(
    run_daily_job,
    trigger="cron",
    hour=11,
    minute=25,
    id="telegram_daily_forward",
    max_instances=1,
    coalesce=True,
    misfire_grace_time=3600,
)

if __name__ == "__main__":
    logging.info("Scheduler started. Next execution: 08:00 Africa/Addis_Ababa")
    scheduler.start()
