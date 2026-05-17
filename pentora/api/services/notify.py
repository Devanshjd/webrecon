"""Send notifications after a scan completes."""
import httpx

from ..db import SessionLocal
from .. import models


async def notify_scan_done(scan_id: int):
    db = SessionLocal()
    try:
        s = db.get(models.Scan, scan_id)
        if not s:
            return
        org = s.target.org
        crit_high = sum(s.summary.get(k, 0) for k in ("Critical", "High"))

        if org.slack_webhook_url:
            text = (
                f":shield: *Pentora scan complete* — {s.target.label or s.target.url}\n"
                f"Risk *{s.risk_score}/10* · {crit_high} critical/high · {len(s.findings)} total findings"
            )
            try:
                async with httpx.AsyncClient(timeout=10) as c:
                    await c.post(org.slack_webhook_url, json={"text": text})
            except Exception:
                pass
        # email notify is a no-op until Resend/Postmark is wired
    finally:
        db.close()
