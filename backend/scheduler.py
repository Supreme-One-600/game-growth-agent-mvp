from apscheduler.schedulers.asyncio import AsyncIOScheduler
from backend.config import settings
from backend.db import SessionLocal
from backend.agents.orchestrator import GrowthOrchestrator


scheduler = AsyncIOScheduler()


async def scheduled_daily_report():
    db = SessionLocal()
    try:
        orchestrator = GrowthOrchestrator(db)
        await orchestrator.run_daily_loop()
    finally:
        db.close()


def start_scheduler():
    if scheduler.running:
        return
    scheduler.add_job(
        scheduled_daily_report,
        trigger="cron",
        hour=settings.daily_report_hour,
        minute=0,
        id="daily_growth_report",
        replace_existing=True,
    )
    scheduler.start()
