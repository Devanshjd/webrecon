"""Tiny in-process scheduler — checks every minute for due scheduled scans.
Production should swap this for a real cron / Celery beat."""
import asyncio
from datetime import datetime, timedelta

from ..db import SessionLocal
from .. import models
from .scan_runner import run_scan


CHECK_INTERVAL = 60  # seconds


def _due(t: models.Target, now: datetime) -> bool:
    if t.schedule == "off" or not t.verified:
        return False
    if t.last_scheduled_at is None:
        return True
    delta = now - t.last_scheduled_at
    if t.schedule == "daily" and delta >= timedelta(hours=24):
        return True
    if t.schedule == "weekly" and delta >= timedelta(days=7):
        return True
    return False


async def loop():
    while True:
        try:
            await tick()
        except Exception as e:
            print(f"[scheduler] error: {e!r}")
        await asyncio.sleep(CHECK_INTERVAL)


async def tick():
    db = SessionLocal()
    try:
        now = datetime.utcnow()
        targets = db.query(models.Target).filter(models.Target.schedule != "off",
                                                 models.Target.verified == True).all()  # noqa
        for t in targets:
            if _due(t, now):
                s = models.Scan(target_id=t.id, modules="all", state="queued")
                db.add(s)
                t.last_scheduled_at = now
                db.commit()
                db.refresh(s)
                asyncio.create_task(run_scan(s.id))
    finally:
        db.close()
