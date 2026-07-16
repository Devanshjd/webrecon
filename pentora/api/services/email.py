"""Email sending: Resend HTTP API first, SMTP fallback, no-op if neither configured."""
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

import httpx

from ..config import settings


async def send_email(to: str, subject: str, html: str, text: str = "") -> tuple[bool, str]:
    """Return (ok, message)."""
    if not text:
        # crude html→text fallback
        import re
        text = re.sub(r"<[^>]+>", "", html)

    if settings.resend_api_key:
        try:
            async with httpx.AsyncClient(timeout=15) as c:
                r = await c.post(
                    "https://api.resend.com/emails",
                    headers={"Authorization": f"Bearer {settings.resend_api_key}"},
                    json={
                        "from": settings.email_from,
                        "to": [to],
                        "subject": subject,
                        "html": html,
                        "text": text,
                    },
                )
            if r.status_code < 300:
                return True, "resend:ok"
            return False, f"resend:{r.status_code}:{r.text[:200]}"
        except Exception as e:
            return False, f"resend:err:{e!r}"

    if settings.smtp_host:
        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = settings.email_from
            msg["To"] = to
            msg.attach(MIMEText(text, "plain"))
            msg.attach(MIMEText(html, "html"))
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as s:
                if settings.smtp_starttls:
                    s.starttls()
                if settings.smtp_user:
                    s.login(settings.smtp_user, settings.smtp_password)
                s.sendmail(settings.email_from, [to], msg.as_string())
            return True, "smtp:ok"
        except Exception as e:
            return False, f"smtp:err:{e!r}"

    return False, "no-email-provider-configured"


# --- reusable templates -----------------------------------------------------

def _shell(title: str, body: str, cta_url: str = "", cta_label: str = "") -> str:
    cta = ""
    if cta_url:
        cta = f"""
        <p style="margin:32px 0;">
          <a href="{cta_url}" style="background:#5eead4;color:#070709;padding:12px 22px;
             border-radius:999px;font-weight:600;text-decoration:none;font-family:sans-serif;">
            {cta_label or "Open in Pentora"}
          </a>
        </p>"""
    return f"""<!doctype html>
<html><body style="background:#070709;color:#ededf2;font-family:-apple-system,Segoe UI,Roboto,sans-serif;padding:32px;">
  <div style="max-width:520px;margin:auto;background:#0c0c10;border:1px solid rgba(255,255,255,0.05);border-radius:16px;padding:32px;">
    <div style="font-size:20px;font-weight:600;color:#5eead4;letter-spacing:-0.02em;">Pentora</div>
    <h1 style="font-size:22px;margin:16px 0 8px;">{title}</h1>
    {body}
    {cta}
    <hr style="border:0;border-top:1px solid rgba(255,255,255,0.08);margin:32px 0;">
    <p style="font-size:12px;color:#5a5a6a;margin:0;">
      You're receiving this because email notifications are enabled for your workspace.
      Manage in <a href="{settings.frontend_url}/settings/notifications" style="color:#5eead4;">Settings → Notifications</a>.
    </p>
  </div>
</body></html>"""


def scan_done_email(target_label: str, risk: float, summary: dict, scan_url: str) -> tuple[str, str]:
    counts = " · ".join(f"{k}: {v}" for k, v in summary.items() if v)
    body = f"""
    <p style="color:#a3a3b3;">Your scan of <strong style="color:#ededf2;">{target_label}</strong> finished.</p>
    <div style="background:#070709;border:1px solid rgba(255,255,255,0.08);border-radius:10px;padding:20px;margin:16px 0;">
      <div style="font-size:36px;font-weight:700;">Risk {risk}/10</div>
      <div style="color:#a3a3b3;margin-top:4px;">{counts or 'no findings'}</div>
    </div>"""
    subject = f"Scan complete — {target_label} (risk {risk}/10)"
    return subject, _shell("Scan complete", body, scan_url, "View report")


def high_finding_email(target_label: str, count: int, scan_url: str) -> tuple[str, str]:
    body = f"""
    <p style="color:#a3a3b3;">Pentora just found <strong style="color:#e35d00;">{count}</strong>
    critical or high-severity issue(s) on <strong style="color:#ededf2;">{target_label}</strong>.</p>
    <p style="color:#a3a3b3;">Review immediately — attackers scan the same paths.</p>"""
    subject = f"⚠️  {count} high-severity finding(s) — {target_label}"
    return subject, _shell("High-severity finding detected", body, scan_url, "See findings")


def welcome_email(name: str, dashboard_url: str) -> tuple[str, str]:
    body = f"""
    <p style="color:#a3a3b3;">Hey {name}, welcome to Pentora.</p>
    <p style="color:#a3a3b3;">Your first scan is a click away. Add a target, verify ownership,
    and Pentora will run all 11 detection modules in parallel — usually done in under a minute.</p>"""
    subject = "Welcome to Pentora"
    return subject, _shell("Welcome to Pentora", body, dashboard_url, "Open dashboard")
