"""Send notifications after a scan completes."""
import httpx

from ..config import settings
from ..db import SessionLocal
from .. import models
from .email import send_email, scan_done_email, high_finding_email


async def notify_scan_done(scan_id: int):
    db = SessionLocal()
    try:
        s = db.get(models.Scan, scan_id)
        if not s:
            return
        org = s.target.org
        crit_high = sum(s.summary.get(k, 0) for k in ("Critical", "High"))
        target_label = s.target.label or s.target.url
        scan_url = f"{settings.frontend_url}/scans/{s.id}"

        # Slack (if configured)
        if org.slack_webhook_url:
            text = (
                f":shield: *Pentora scan complete* — {target_label}\n"
                f"Risk *{s.risk_score}/10* · {crit_high} critical/high · {len(s.findings)} total findings\n"
                f"<{scan_url}|View report>"
            )
            try:
                async with httpx.AsyncClient(timeout=10) as c:
                    await c.post(org.slack_webhook_url, json={"text": text})
            except Exception:
                pass

        # Email(s) — one per opted-in member with the appropriate email
        recipients = set()
        if org.notify_email_on_scan_done:
            for m in org.members:
                if m.user.email:
                    recipients.add(m.user.email)
        for to in recipients:
            subj, html = scan_done_email(target_label, s.risk_score, s.summary or {}, scan_url)
            await send_email(to, subj, html)

        # High-severity dedicated alert
        if crit_high > 0 and org.notify_email_on_high_finding:
            high_recips = {m.user.email for m in org.members if m.user.email}
            for to in high_recips:
                subj, html = high_finding_email(target_label, crit_high, scan_url)
                await send_email(to, subj, html)
    finally:
        db.close()


async def notify_welcome(user_id: str):
    """Send the welcome email — call after user creation."""
    from .email import welcome_email
    db = SessionLocal()
    try:
        u = db.get(models.User, user_id)
        if not u or not u.email:
            return
        subj, html = welcome_email(u.name or u.email.split("@")[0], f"{settings.frontend_url}/dashboard")
        await send_email(u.email, subj, html)
    finally:
        db.close()
