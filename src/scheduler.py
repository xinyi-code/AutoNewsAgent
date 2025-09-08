from __future__ import annotations

from loguru import logger
from apscheduler.schedulers.blocking import BlockingScheduler
from datetime import datetime
from tenacity import retry, stop_after_attempt, wait_exponential
from src.config import config
from src.workflows.news_flow import run_news_flow


@retry(stop=stop_after_attempt(2), wait=wait_exponential(multiplier=1, min=2, max=10))
def _job_wrapper():
    logger.info("Scheduled job started")
    run_news_flow()


def run_daily_scheduler():
    sched_time = config.schedule_time  # format HH:MM
    hour, minute = [int(x) for x in sched_time.split(":", 1)]
    scheduler = BlockingScheduler()
    scheduler.add_job(_job_wrapper, "cron", hour=hour, minute=minute, id="daily_news")
    logger.info(f"Scheduler started, job at {hour:02d}:{minute:02d} daily")
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        logger.info("Scheduler stopped")
